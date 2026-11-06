
from datetime import datetime

class VersaoDocumento:
    def __init__(self, id_versao, numero_versao, caminho_arquivo, documento):
        self.id_versao = id_versao
        self.numero_versao = numero_versao
        self.caminho_arquivo = caminho_arquivo
        self.documento = documento
        self.data_publicacao = None
        self.vigente = False

        self.documento.versoes.append(self)

    def publicar(self):
        self.data_publicacao = datetime.now()
        self.definir_como_vigente()

    def definir_como_vigente(self):
        for versao in self.documento.versoes:
            versao.vigente = False

        self.vigente = True

    def arquivar(self):
        self.vigente = False
