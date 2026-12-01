
from pathlib import Path
import pymupdf

caminho_pdf = Path(r"C:\3 modulo arthur\trabalho AI.pdf")
pasta_idiomas = Path.home() / "AppData" / "Local" / "Programs" / "Tesseract-OCR" / "tessdata"

if not caminho_pdf.is_file():
    print("PDF não encontrado!")
    raise SystemExit(1)

if not (pasta_idiomas / "eng.traineddata").is_file():
    print("Dados do Tesseract em inglês não encontrados!")
    raise SystemExit(1)

try:
    with pymupdf.open(caminho_pdf) as documento:
        print(f"Arquivo: {caminho_pdf.name}")
        print(f"Total de páginas: {len(documento)}")

        pagina = documento[0]

        print("\nExecutando OCR na primeira página...")

        pagina_ocr = pagina.get_textpage_ocr(
            language="por+eng",
            dpi=300,
            full=True,
            tessdata=str(pasta_idiomas)
        )

        texto = pagina.get_text(textpage=pagina_ocr)

        print("\n--- TEXTO RECONHECIDO ---")

        if texto.strip():
            print(texto[:3000])
        else:
            print("Nenhum texto reconhecido.")

except Exception as erro:
    print(f"Erro durante o OCR: {erro}")
