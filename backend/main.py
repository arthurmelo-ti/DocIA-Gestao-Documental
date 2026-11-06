from setor import Setor
from perfil import Perfil
from usuario import Usuario
from consulta import Consulta
from resposta_ia import RespostaIA
from categoria import Categoria
from documento import Documento
from versao_doc import VersaoDocumento
from fonte_consulta import FonteConsulta

ti = Setor(1, "TI", "Tecnologia da Informação")

admin = Perfil(1, "Administrador", "Acesso completo")

usuario = Usuario(1, "Arthur", "arthur@exemplo.com", "senha_teste", ti, admin)

consulta = Consulta(1, "Como configurar o Outlook?", usuario)

resposta = RespostaIA(1, "", consulta)

resposta.gerarResposta("Consulte o manual de configuração do Outlook.")

print("Usuário:", usuario.nome)
print("Setor:", usuario.setor.nome)
print("Perfil:", usuario.perfil.nome)
print("Pergunta:", consulta.pergunta)
print("Resposta:", resposta.conteudo)

categoria = Categoria(1, "Manual", "Documentos de orientação")

print("Categoria:", categoria.nome)

categoria.alterar("Procedimento", "Procedimentos internos da empresa")

print("Categoria atualizada:", categoria.nome)


print("\n--- TESTE DE DOCUMENTOS ---")

categoria_manual = Categoria(2, "Manual", "Manuais internos")

documento = Documento(
    1,
    "Configuração do Outlook",
    "Manual para configurar contas de e-mail",
    ti,
    categoria_manual
)

print(documento.consultar())

documento.alterar(
    "Manual de Configuração do Outlook",
    "Procedimento atualizado para configurar o Outlook"
)

print("\nDocumento atualizado:")
print(documento.consultar())

documento.desativar()

print("\nDocumento desativado:")
print(documento.ativo)


print("\n--- TESTE DE VERSIONAMENTO ---")

doc_versao = Documento(
    2,
    "Manual do Outlook",
    "Procedimento de configuração",
    ti,
    categoria_manual
)

versao1 = VersaoDocumento(1, "1.0", "outlook_v1.pdf", doc_versao)
versao1.publicar()

print("Versão 1.0 vigente:", versao1.vigente)

versao2 = VersaoDocumento(2, "2.0", "outlook_v2.pdf", doc_versao)
versao2.publicar()

print("Versão 1.0 vigente:", versao1.vigente)
print("Versão 2.0 vigente:", versao2.vigente)
print("Total de versões:", len(doc_versao.versoes))


print("\n--- TESTE DE FONTES DA IA ---")

fonte1 = FonteConsulta(
    1,
    "Para configurar o Outlook, adicione a conta corporativa.",
    3,
    versao2,
    resposta
)

print(fonte1.registrar_fonte())
