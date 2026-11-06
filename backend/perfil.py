class Perfil:
    def __init__(self, id_perfil, nome, descricao):
        self.id_perfil = id_perfil
        self.nome = nome
        self.descricao = descricao
    def alterar(self, novo_nome, nova_descricao):
        self.nome = novo_nome
        self.descricao = nova_descricao  