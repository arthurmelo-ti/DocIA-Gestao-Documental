
class FonteConsulta:
    def __init__(self, id_fonte, trecho_utilizado, pagina, versao_documento, resposta):
        self.id_fonte = id_fonte
        self.trecho_utilizado = trecho_utilizado
        self.pagina = pagina
        self.versao_documento = versao_documento
        self.resposta = resposta

    def registrar_fonte(self):
        return (
            f"Documento: {self.versao_documento.documento.titulo}\n"
            f"Versão: {self.versao_documento.numero_versao}\n"
            f"Página: {self.pagina}\n"
            f"Trecho: {self.trecho_utilizado}"
        )
