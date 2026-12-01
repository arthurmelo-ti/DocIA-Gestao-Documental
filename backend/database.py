import sqlite3
from pathlib import Path

PASTA_DADOS = Path(__file__).resolve().parent / "dados"
CAMINHO_BANCO = PASTA_DADOS / "docia.db"


def conectar():
    PASTA_DADOS.mkdir(exist_ok=True)

    conexao = sqlite3.connect(CAMINHO_BANCO)

    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.row_factory = sqlite3.Row

    return conexao

def inicializar_banco():

    conexao = conectar()

    try:
        conexao.executescript("""
            CREATE TABLE IF NOT EXISTS setor (
                id_setor INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                descricao TEXT
            );

            CREATE TABLE IF NOT EXISTS documento (
                id_documento INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT,
                id_setor INTEGER NOT NULL,
                id_categoria INTEGER NOT NULL,
                data_cadastro TEXT DEFAULT CURRENT_TIMESTAMP,
                ativo INTEGER NOT NULL DEFAULT 1,

                FOREIGN KEY (id_setor) REFERENCES setor(id_setor),
                FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
            );

            CREATE TABLE IF NOT EXISTS versao_documento (
                id_versao INTEGER PRIMARY KEY AUTOINCREMENT,
                id_documento INTEGER NOT NULL,
                numero_versao TEXT NOT NULL,
                caminho_arquivo TEXT NOT NULL,
                data_publicacao TEXT,
                vigente INTEGER NOT NULL DEFAULT 0,

                FOREIGN KEY (id_documento) REFERENCES documento(id_documento),
                UNIQUE (id_documento, numero_versao)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_versao_vigente
            ON versao_documento (id_documento)
            WHERE vigente = 1;
        """)

        conexao.commit()

    finally:
        conexao.close()

    print("Banco de dados inicializado com sucesso!")

if __name__ == "__main__":
    inicializar_banco()