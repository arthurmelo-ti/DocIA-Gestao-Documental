from datetime import datetime

class Consulta:
    def __init__(self, id_consulta, pergunta, usuario):
        self.id_consulta = id_consulta
        self.pergunta = pergunta
        self.usuario = usuario
        self.data_hora = datetime.now()
    def realizar(self):
        if not self.pergunta.strip():
            return "Erro: a pergunta não pode estar vazia."
        
        return f"Consulta {self.id_consulta} pronta para processamento pela IA."