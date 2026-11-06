from datetime import datetime

class RespostaIA:
    def __init__(self, id_resposta, conteudo, consulta):
        self.id_resposta = id_resposta
        self.conteudo = conteudo
        self.consulta = consulta
        self.data_hora = datetime.now()
    def gerarResposta(self, novo_conteudo):
        if not novo_conteudo.strip():
            return False

        self.conteudo = novo_conteudo
        return True