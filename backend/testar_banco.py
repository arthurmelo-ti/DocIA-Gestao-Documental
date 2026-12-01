from database import conectar

conexao = conectar()

try:
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO setor (nome, descricao)
        VALUES (?, ?)
    """, ("TI", "Tecnologia da Informação"))

    cursor.execute("""
        INSERT OR IGNORE INTO categoria (nome, descricao)
        VALUES (?, ?)
    """, ("Manual", "Manuais internos da empresa"))

    conexao.commit()

    print("Setor e categoria cadastrados!")

    setores = cursor.execute(
        "SELECT * FROM setor"
    ).fetchall()

    for setor in setores:
        print("Setor:", setor["nome"])

    categorias = cursor.execute(
        "SELECT * FROM categoria"
    ).fetchall()

    for categoria in categorias:
        print("Categoria:", categoria["nome"])

        # BUSCAR ID DO SETOR

    setor = cursor.execute(
        "SELECT id_setor FROM setor WHERE nome = ?",
        ("TI",)
    ).fetchone()

    id_setor = setor["id_setor"]

    # BUSCAR ID DA CATEGORIA

    categoria = cursor.execute(
        "SELECT id_categoria FROM categoria WHERE nome = ?",
        ("Manual",)
    ).fetchone()

    id_categoria = categoria["id_categoria"]

    # CADASTRAR DOCUMENTO

    titulo = "Manual de Configuração do Outlook"

    documento_existente = cursor.execute(
        """
        SELECT id_documento
        FROM documento
        WHERE titulo = ? AND id_setor = ?
        """,
        (titulo, id_setor)
    ).fetchone()

    if documento_existente:
        id_documento = documento_existente["id_documento"]

    else:
        cursor.execute(
            """
            INSERT INTO documento
            (titulo, descricao, id_setor, id_categoria)
            VALUES (?, ?, ?, ?)
            """,
            (
                titulo,
                "Procedimento para configurar o Outlook",
                id_setor,
                id_categoria
            )
        )

        id_documento = cursor.lastrowid

    # CADASTRAR VERSÃO DO DOCUMENTO

    cursor.execute(
        """
        INSERT OR IGNORE INTO versao_documento
        (id_documento, numero_versao, caminho_arquivo, vigente)
        VALUES (?, ?, ?, ?)
        """,
        (
            id_documento,
            "1.0",
            "outlook_v1.pdf",
            1
        )
    )

    conexao.commit()

    print("Documento e versão cadastrados com sucesso!")

    # CONSULTAR DOCUMENTO CADASTRADO

    resultado = cursor.execute(
        """
        SELECT
            d.titulo,
            s.nome AS setor,
            c.nome AS categoria,
            v.numero_versao,
            v.vigente

        FROM documento d

        JOIN setor s
            ON d.id_setor = s.id_setor

        JOIN categoria c
            ON d.id_categoria = c.id_categoria

        JOIN versao_documento v
            ON d.id_documento = v.id_documento

        WHERE d.id_documento = ?
        """,
        (id_documento,)
    ).fetchone()

    print("\n--- DOCUMENTO CADASTRADO ---")
    print("Título:", resultado["titulo"])
    print("Setor:", resultado["setor"])
    print("Categoria:", resultado["categoria"])
    print("Versão:", resultado["numero_versao"])
    print("Vigente:", "Sim" if resultado["vigente"] else "Não")

finally:
    conexao.close()