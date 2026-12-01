
import json
from pathlib import Path

from documentos_banco import listar_documentos_disponiveis
from buscar_pdf import extrair_documento, pesquisar


# PASTA PARA O CACHE DOS DOCUMENTOS

PASTA_CACHE = (
    Path(__file__).resolve().parent
    / "dados"
    / "cache_documentos"
)

PASTA_CACHE.mkdir(parents=True, exist_ok=True)


# CARREGAR TEXTO DE UM DOCUMENTO

def carregar_paginas(documento):

    caminho = documento["caminho"]
    id_documento = documento["id_documento"]

    caminho_cache = (
        PASTA_CACHE / f"documento_{id_documento}.json"
    )

    info = caminho.stat()

    # Verificar se existe um cache atualizado
    if caminho_cache.is_file():

        try:
            dados = json.loads(
                caminho_cache.read_text(encoding="utf-8")
            )

            if (
                dados.get("arquivo") == str(caminho)
                and dados.get("tamanho") == info.st_size
                and dados.get("modificado_ns") == info.st_mtime_ns
                and dados.get("versao") == documento["versao"]
                and dados.get("paginas")
            ):
                print(f"Cache encontrado: {documento['titulo']}")
                return dados["paginas"]

        except (OSError, ValueError, TypeError):
            print("Cache inválido. Extraindo novamente...")

    # Extrair texto quando não houver cache válido
    print(f"Extraindo: {documento['titulo']}")

    paginas = extrair_documento(caminho)

    # Não armazenar páginas vazias
    if not any(pagina["texto"].strip() for pagina in paginas):
        print("Nenhum texto encontrado neste documento.")
        return []

    dados = {
        "arquivo": str(caminho),
        "tamanho": info.st_size,
        "modificado_ns": info.st_mtime_ns,
        "versao": documento["versao"],
        "paginas": paginas
    }

    caminho_cache.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Texto armazenado no cache!")

    return paginas


# PESQUISAR EM TODOS OS DOCUMENTOS

def buscar_em_documentos(pergunta):

    documentos = listar_documentos_disponiveis()
    resultados_gerais = []

    for documento in documentos:

        try:
            paginas = carregar_paginas(documento)

            resultados = pesquisar(pergunta, paginas)

            for resultado in resultados:

                resultados_gerais.append({
                    "id_documento": documento["id_documento"],
                    "titulo": documento["titulo"],
                    "versao": documento["versao"],
                    "arquivo": documento["caminho"].name,
                    "pagina": resultado["pagina"],
                    "trecho": resultado["trecho"],
                    "pontuacao": resultado["pontuacao"]
                })

        except Exception as erro:
            print(
                f"Erro no documento {documento['id_documento']}: "
                f"{erro}"
            )

    # Organizar pela relevância
    resultados_gerais.sort(
        key=lambda item: item["pontuacao"],
        reverse=True
    )

    return resultados_gerais[:5]


# TESTE PELO TERMINAL

if __name__ == "__main__":

    pergunta = input("Digite sua pergunta: ").strip()

    if not pergunta:
        print("Digite uma pergunta válida.")
        raise SystemExit(1)

    resultados = buscar_em_documentos(pergunta)

    if not resultados:
        print("\nNenhuma informação encontrada.")

    for resultado in resultados:

        print("\n--- RESULTADO ---")
        print(f"Documento: {resultado['titulo']}")
        print(f"Versão: {resultado['versao']}")
        print(f"Página: {resultado['pagina']}")
        print(f"Relevância: {resultado['pontuacao']}")
        print(f"Trecho: {resultado['trecho']}")
