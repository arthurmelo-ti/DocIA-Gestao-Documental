from flask import Flask, request, send_file
from database import conectar
from pathlib import Path
from uuid import uuid4
from buscar_documentos import buscar_em_documentos
from responder_ia import gerar_resposta, filtrar_resultados

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path=""
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.json.ensure_ascii = False


PASTA_UPLOADS = Path(__file__).resolve().parent / "uploads"
PASTA_UPLOADS.mkdir(exist_ok=True)


@app.route("/")
def inicio():
    return app.send_static_file("index.html")


@app.route("/api/status", methods=["GET"])
def verificar_status():
    return {
        "sistema": "DocIA",
        "status": "online",
        "mensagem": "API funcionando corretamente!"
    }





@app.route("/api/consultas", methods=["POST"])
def receber_consulta():

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return {"erro": "Envie um JSON válido."}, 400

    pergunta = dados.get("pergunta", "")

    if not isinstance(pergunta, str) or not pergunta.strip():
        return {"erro": "A pergunta não pode estar vazia."}, 400

    pergunta = pergunta.strip()

    # BUSCAR NOS DOCUMENTOS CADASTRADOS NO SQLITE

    try:
        resultados = buscar_em_documentos(pergunta)

        # Manter apenas os trechos mais relevantes
        resultados = filtrar_resultados(resultados)

    except Exception:
        app.logger.exception("Erro na busca documental")

        return {
            "erro": "Não foi possível pesquisar nos documentos."
        }, 500

    # CASO NÃO ENCONTRE INFORMAÇÕES

    if not resultados:
        return {
            "pergunta": pergunta,
            "resposta_ia": (
                "Não encontrei informações suficientes "
                "nos documentos cadastrados."
            ),
            "total_resultados": 0,
            "resultados": []
        }, 200

    # GERAR RESPOSTA COM O QWEN3 LOCAL

    try:
        resposta_ia = gerar_resposta(pergunta, resultados)

    except Exception:
        app.logger.exception("Erro ao consultar o Ollama")

        return {
            "erro": (
                "Não foi possível gerar a resposta. "
                "Verifique se o Ollama está funcionando."
            )
        }, 503

    # RETORNAR A RESPOSTA E AS FONTES

    return {
        "pergunta": pergunta,
        "resposta_ia": resposta_ia,
        "total_resultados": len(resultados),
        "resultados": resultados
    }, 200


@app.route("/api/documentos", methods=["GET"])
def listar_documentos():

    conexao = conectar()

    try:
        documentos = conexao.execute("""
            SELECT
                d.id_documento,
                d.titulo,
                d.descricao,
                s.nome AS setor,
                c.nome AS categoria,
                v.numero_versao

            FROM documento d

            JOIN setor s
                ON d.id_setor = s.id_setor

            JOIN categoria c
                ON d.id_categoria = c.id_categoria

            LEFT JOIN versao_documento v
                ON d.id_documento = v.id_documento
                AND v.vigente = 1

            WHERE d.ativo = 1

            ORDER BY d.titulo
        """).fetchall()

        return {
            "documentos": [
                dict(documento) for documento in documentos
            ]
        }

    finally:
        conexao.close()


@app.route("/api/documentos", methods=["POST"])
def cadastrar_documento():

    titulo = request.form.get("titulo", "").strip()
    descricao = request.form.get("descricao", "").strip()
    arquivo = request.files.get("arquivo")


    try:
        id_setor = int(request.form.get("id_setor", ""))
        id_categoria = int(request.form.get("id_categoria", ""))

    except (ValueError, TypeError):
        return {"erro": "Setor ou categoria inválidos."}, 400


    if not titulo:
        return {"erro": "O título é obrigatório."}, 400

    if not arquivo or not arquivo.filename:
        return {"erro": "Selecione um arquivo PDF."}, 400

    if not arquivo.filename.lower().endswith(".pdf"):
        return {"erro": "Apenas arquivos PDF são permitidos."}, 400

    if arquivo.stream.read(5) != b"%PDF-":
        return {"erro": "O arquivo não parece ser um PDF válido."}, 400

    arquivo.stream.seek(0)


    conexao = conectar()
    caminho_arquivo = None

    try:


        setor = conexao.execute(
            "SELECT id_setor FROM setor WHERE id_setor = ?",
            (id_setor,)
        ).fetchone()


        categoria = conexao.execute(
            "SELECT id_categoria FROM categoria WHERE id_categoria = ?",
            (id_categoria,)
        ).fetchone()

        if not setor or not categoria:
            return {
                "erro": "Setor ou categoria não encontrados."
            }, 400


        nome_arquivo = f"{uuid4().hex}.pdf"
        caminho_arquivo = PASTA_UPLOADS / nome_arquivo


        arquivo.save(caminho_arquivo)


        cursor = conexao.execute("""
            INSERT INTO documento (
                titulo,
                descricao,
                id_setor,
                id_categoria
            )
            VALUES (?, ?, ?, ?)
        """, (
            titulo,
            descricao,
            id_setor,
            id_categoria
        ))

        id_documento = cursor.lastrowid


        conexao.execute("""
            INSERT INTO versao_documento (
                id_documento,
                numero_versao,
                caminho_arquivo,
                data_publicacao,
                vigente
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, ?)
        """, (
            id_documento,
            "1.0",
            f"uploads/{nome_arquivo}",
            1
        ))

        conexao.commit()

        return {
            "mensagem": "Documento cadastrado com sucesso!",
            "id_documento": id_documento
        }, 201

    except Exception:

        conexao.rollback()

        if caminho_arquivo is not None:
            caminho_arquivo.unlink(missing_ok=True)

        app.logger.exception("Erro ao cadastrar documento")

        return {
            "erro": "Erro ao cadastrar documento."
        }, 500

    finally:
        conexao.close()


@app.route("/api/setores", methods=["GET"])
def listar_setores():

    conexao = conectar()

    try:
        setores = conexao.execute("""
            SELECT
                id_setor,
                nome

            FROM setor

            ORDER BY nome
        """).fetchall()

        return {
            "setores": [dict(setor) for setor in setores]
        }

    finally:
        conexao.close()


@app.route("/api/categorias", methods=["GET"])
def listar_categorias():

    conexao = conectar()

    try:
        categorias = conexao.execute("""
            SELECT
                id_categoria,
                nome

            FROM categoria

            ORDER BY nome
        """).fetchall()

        return {
            "categorias": [dict(categoria) for categoria in categorias]
        }

    finally:
        conexao.close()


# ABRIR PDF ORIGINAL DO DOCUMENTO

@app.route("/api/documentos/<int:id_documento>/arquivo", methods=["GET"])
def abrir_documento(id_documento):

    conexao = conectar()

    try:
        documento = conexao.execute("""
            SELECT
                v.caminho_arquivo

            FROM documento d

            JOIN versao_documento v
                ON d.id_documento = v.id_documento

            WHERE
                d.id_documento = ?
                AND d.ativo = 1
                AND v.vigente = 1

        """, (id_documento,)).fetchone()

    finally:
        conexao.close()

    if not documento:
        return {"erro": "Documento não encontrado."}, 404

    # Montar e validar o caminho do arquivo
    pasta_permitida = PASTA_UPLOADS.resolve()

    caminho = (
        Path(__file__).resolve().parent
        / documento["caminho_arquivo"]
    ).resolve()

    # Impedir acesso a arquivos fora da pasta uploads
    if not caminho.is_relative_to(pasta_permitida):
        return {"erro": "Caminho não permitido."}, 403

    if caminho.suffix.lower() != ".pdf":
        return {"erro": "Arquivo inválido."}, 400

    if not caminho.is_file():
        return {"erro": "PDF não encontrado."}, 404

    return send_file(
        caminho,
        mimetype="application/pdf",
        as_attachment=False,
        download_name=f"documento_{id_documento}.pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
