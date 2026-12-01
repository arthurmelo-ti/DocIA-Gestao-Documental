import json
from pathlib import Path
import pymupdf
import re
import unicodedata


# CONFIGURAÇÕES

CAMINHO_PDF = (
    Path(__file__).resolve().parent
    / "documentos_teste"
    / "manual_outlook.pdf"
)

PASTA_IDIOMAS = (
    Path.home()
    / "AppData"
    / "Local"
    / "Programs"
    / "Tesseract-OCR"
    / "tessdata"
)

CAMINHO_CACHE = (
    Path(__file__).resolve().parent
    / "dados"
    / "texto_trabalho_ai.json"
)

# NORMALIZAR O TEXTO

def normalizar(texto):
    texto = texto.lower()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )

    return texto


# EXTRAIR TEXTO DO PDF


def extrair_documento(caminho):

    paginas = []

    with pymupdf.open(caminho) as documento:

        print(f"\nDocumento: {caminho.name}")
        print(f"Total de páginas: {len(documento)}\n")

        for numero, pagina in enumerate(documento, start=1):

            print(f"Lendo página {numero}/{len(documento)}...")

            texto = pagina.get_text("text")

            # Se não houver texto, utilizar OCR
            if not texto.strip():

                if not (
                    (PASTA_IDIOMAS / "por.traineddata").is_file()
                    and (PASTA_IDIOMAS / "eng.traineddata").is_file()
                ):
                    raise RuntimeError(
                        "Este PDF precisa de OCR, mas os idiomas "
                        "do Tesseract não foram encontrados."
                    )

                pagina_ocr = pagina.get_textpage_ocr(
                    language="por+eng",
                    dpi=300,
                    full=True,
                    tessdata=str(PASTA_IDIOMAS)
                )

                texto = pagina.get_text(textpage=pagina_ocr)

            # Guardar a página e o texto extraído
            paginas.append({
                "numero": numero,
                "texto": texto
            })

    return paginas



# DIVIDIR O TEXTO EM TRECHOS

def dividir_trechos(texto, tamanho=900, sobreposicao=200):

    texto = " ".join(texto.split())

    trechos = []
    inicio = 0

    while inicio < len(texto):

        fim = min(inicio + tamanho, len(texto))

        trechos.append(texto[inicio:fim])

        if fim == len(texto):
            break

        inicio = fim - sobreposicao

    return trechos


# PESQUISAR NOS DOCUMENTOS

def pesquisar(pergunta, paginas):

    palavras_ignoradas = {
        "qual", "quais", "como", "onde",
        "para", "com", "uma", "uns",
        "das", "dos", "que", "por",
        "esse", "essa", "este", "esta",
        "sobre"
    }

    palavras = re.findall(
        r"[a-z0-9]+",
        normalizar(pergunta)
    )

    palavras = [
        palavra for palavra in palavras
        if len(palavra) >= 3
        and palavra not in palavras_ignoradas
    ]

    if not palavras:
        return []

    resultados = []

    for pagina in paginas:

        trechos = dividir_trechos(pagina["texto"])

        for trecho in trechos:

            texto_normalizado = normalizar(trecho)
            palavras_trecho = re.findall(
                r"[a-z0-9]+",
                texto_normalizado
            )

            # Calcular a relevância
            pontuacao = sum(
                palavras_trecho.count(palavra)
                for palavra in palavras
            )

            # Bônus quando todas as palavras aparecem
            if all(
                palavra in palavras_trecho
                for palavra in palavras
            ):
                pontuacao += 5

            if pontuacao > 0:

                resultados.append({
                    "pagina": pagina["numero"],
                    "trecho": trecho,
                    "pontuacao": pontuacao
                })

    resultados.sort(
        key=lambda resultado: resultado["pontuacao"],
        reverse=True
    )

    return resultados[:3]


# PROGRAMA PRINCIPAL


def carregar_documento():

    # Identificar o PDF atual
    info_arquivo = CAMINHO_PDF.stat()

    # Reutilizar o texto caso o PDF não tenha mudado
    if CAMINHO_CACHE.is_file():

        dados = json.loads(
            CAMINHO_CACHE.read_text(encoding="utf-8")
        )

        if (
            dados.get("arquivo") == str(CAMINHO_PDF.resolve())
            and dados.get("tamanho") == info_arquivo.st_size
            and dados.get("modificado_ns") == info_arquivo.st_mtime_ns
        ):
            print("Utilizando texto extraído anteriormente!")
            return dados["paginas"]

    # Extrair texto somente quando necessário
    paginas = extrair_documento(CAMINHO_PDF)

    CAMINHO_CACHE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    dados = {
        "arquivo": str(CAMINHO_PDF.resolve()),
        "tamanho": info_arquivo.st_size,
        "modificado_ns": info_arquivo.st_mtime_ns,
        "paginas": paginas
    }

    CAMINHO_CACHE.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Texto armazenado para próximas consultas!")

    return paginas


def main():

    if not CAMINHO_PDF.is_file():
        print("PDF não encontrado!")
        return

    try:
        paginas = carregar_documento()

    except Exception as erro:
        print(f"Erro ao ler PDF: {erro}")
        return

    print("\nDocIA pronto para pesquisar!")

    while True:

        pergunta = input(
            "\nDigite sua pergunta (ou 'sair'): "
        ).strip()

        if pergunta.lower() == "sair":
            print("Encerrando DocIA...")
            break

        if not pergunta:
            print("Digite uma pergunta válida.")
            continue

        resultados = pesquisar(pergunta, paginas)

        if not resultados:
            print("\nNenhum trecho relacionado encontrado.")
            continue

        print("\n--- RESULTADOS ENCONTRADOS ---")

        for resultado in resultados:

            print(f"\nPágina: {resultado['pagina']}")
            print(f"Relevância: {resultado['pontuacao']}")
            print(f"Trecho: {resultado['trecho']}")
            print("-" * 50)


if __name__ == "__main__":
    main()
