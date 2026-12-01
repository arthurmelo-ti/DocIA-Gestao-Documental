from pathlib import Path
from database import conectar


# CAMINHOS DO PROJETO

PASTA_BACKEND = Path(__file__).resolve().parent
PASTA_UPLOADS = (PASTA_BACKEND / "uploads").resolve()


# CONSULTAR DOCUMENTOS VIGENTES NO SQLITE

def listar_documentos_disponiveis():

    conexao = conectar()

    try:
        registros = conexao.execute("""
            SELECT
                d.id_documento,
                d.titulo,
                v.numero_versao,
                v.caminho_arquivo

            FROM documento d

            JOIN versao_documento v
                ON d.id_documento = v.id_documento

            WHERE
                d.ativo = 1
                AND v.vigente = 1

            ORDER BY d.titulo
        """).fetchall()

    finally:
        conexao.close()

    documentos = []

    for registro in registros:

        caminho = (
            PASTA_BACKEND / registro["caminho_arquivo"]
        ).resolve()

        # Aceitar somente PDFs armazenados em uploads
        if not caminho.is_relative_to(PASTA_UPLOADS):
            continue

        if caminho.suffix.lower() != ".pdf":
            continue

        # Ignorar arquivos que não existem
        if not caminho.is_file():
            continue

        documentos.append({
            "id_documento": registro["id_documento"],
            "titulo": registro["titulo"],
            "versao": registro["numero_versao"],
            "caminho": caminho
        })

    return documentos


# TESTE PELO TERMINAL

if __name__ == "__main__":

    documentos = listar_documentos_disponiveis()

    print("\n=== DOCUMENTOS DISPONÍVEIS NO DOCIA ===")

    if not documentos:
        print("Nenhum PDF válido encontrado.")

    for documento in documentos:

        print(f"\nID: {documento['id_documento']}")
        print(f"Título: {documento['titulo']}")
        print(f"Versão: {documento['versao']}")
        print(f"Arquivo: {documento['caminho'].name}")