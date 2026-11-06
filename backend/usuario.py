class Usuario:
    def __init__(self, id_usuario, nome, email, senha, setor, perfil):
        self.id_usuario = id_usuario
        self.nome = nome
        self.email = email
        self.senha = senha
        self.setor = setor
        self.perfil = perfil
    def autenticar(self, email, senha):
        if self.email == email and self.senha == senha:
            return True
        else:
            return False