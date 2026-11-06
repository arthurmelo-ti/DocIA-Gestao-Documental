
from datetime import datetime

class Documento:
    def __init__(self, id_documento, titulo, descricao, setor, categoria):
        self.id_documento = id_documento
        self.titulo = titulo
        self.descricao = descricao
        self.setor = setor
        self.categoria = categoria
        self.data_cadastro = datetime.now()
        self.ativo = True
        self.versoes = []

    def alterar(self, novo_titulo, nova_descricao):
        self.titulo = novo_titulo
        self.descricao = nova_descricao

    def consultar(self):
        return (
            f"Documento: {self.titulo}\n"
            f"Descrição: {self.descricao}\n"
            f"Setor: {self.setor.nome}\n"
            f"Categoria: {self.categoria.nome}\n"
            f"Ativo: {self.ativo}"
        )

    def desativar(self):
        self.ativo = False
