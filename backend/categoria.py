class Categoria:
    def __init__(self, id_categoria, nome, descricao):
        self.id_categoria = id_categoria
        self.nome = nome
        self.descricao = descricao

    def alterar(self, novo_nome, nova_descricao):
        self.nome = novo_nome
        self.descricao = nova_descricao