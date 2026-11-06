class Setor:
    def __init__(self, id_setor, nome, descricao):
        self.id_setor = id_setor
        self.nome = nome
        self.descricao = descricao
    def alterar(self, novo_nome, nova_descricao):
        self.nome = novo_nome
        self.descricao = nova_descricao