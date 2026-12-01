
const formulario = document.getElementById("form-cadastro");

const campoSetor = document.getElementById("id_setor");
const campoCategoria = document.getElementById("id_categoria");

const botaoCadastrar = document.getElementById("btn-cadastrar");
const mensagem = document.getElementById("mensagem-cadastro");


// MOSTRAR MENSAGENS NA TELA

function mostrarMensagem(texto, tipo = "") {
    mensagem.textContent = texto;
    mensagem.className = tipo;
}


// PREENCHER UM CAMPO DE SELEÇÃO

function preencherSelect(campo, itens, campoId, textoInicial) {

    campo.replaceChildren();

    const opcaoInicial = new Option(textoInicial, "");
    campo.add(opcaoInicial);

    for (const item of itens) {

        const opcao = new Option(
            item.nome,
            item[campoId]
        );

        campo.add(opcao);
    }
}


// CARREGAR SETORES E CATEGORIAS

async function carregarOpcoes() {

    botaoCadastrar.disabled = true;

    try {

        const [respostaSetores, respostaCategorias] =
            await Promise.all([
                fetch("/api/setores"),
                fetch("/api/categorias")
            ]);

        if (!respostaSetores.ok || !respostaCategorias.ok) {
            throw new Error(
                "Não foi possível carregar setores e categorias."
            );
        }

        const dadosSetores = await respostaSetores.json();
        const dadosCategorias = await respostaCategorias.json();

        preencherSelect(
            campoSetor,
            dadosSetores.setores,
            "id_setor",
            "Selecione um setor"
        );

        preencherSelect(
            campoCategoria,
            dadosCategorias.categorias,
            "id_categoria",
            "Selecione uma categoria"
        );

        if (
            dadosSetores.setores.length === 0 ||
            dadosCategorias.categorias.length === 0
        ) {
            mostrarMensagem(
                "É necessário cadastrar setores e categorias.",
                "erro"
            );
            return;
        }

        botaoCadastrar.disabled = false;

    } catch (erro) {

        campoSetor.replaceChildren(
            new Option("Erro ao carregar setores", "")
        );

        campoCategoria.replaceChildren(
            new Option("Erro ao carregar categorias", "")
        );

        mostrarMensagem(erro.message, "erro");
    }
}


// CADASTRAR DOCUMENTO

formulario.addEventListener("submit", async function(evento) {

    evento.preventDefault();

    const arquivo = document.getElementById("arquivo").files[0];

    if (!arquivo) {
        mostrarMensagem("Selecione um arquivo PDF.", "erro");
        return;
    }

    if (!arquivo.name.toLowerCase().endsWith(".pdf")) {
        mostrarMensagem("Apenas arquivos PDF são permitidos.", "erro");
        return;
    }

    if (arquivo.size > 10 * 1024 * 1024) {
        mostrarMensagem(
            "O arquivo ultrapassa o limite de 10 MB.",
            "erro"
        );
        return;
    }

    const dadosFormulario = new FormData(formulario);

    botaoCadastrar.disabled = true;
    botaoCadastrar.textContent = "Cadastrando...";

    mostrarMensagem("Enviando documento...");

    try {

        const resposta = await fetch("/api/documentos", {
            method: "POST",
            body: dadosFormulario
        });

        if (resposta.status === 413) {
            throw new Error(
                "O tamanho do envio ultrapassa o limite permitido."
            );
        }

        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(
                dados.erro || "Erro ao cadastrar documento."
            );
        }

        mostrarMensagem(
            "Documento cadastrado com sucesso! ID: " +
            dados.id_documento,
            "sucesso"
        );

        formulario.reset();

    } catch (erro) {

        mostrarMensagem(
            "Erro: " + erro.message,
            "erro"
        );

    } finally {

        botaoCadastrar.disabled = false;
        botaoCadastrar.textContent = "Cadastrar documento →";

    }
});


// INICIAR CARREGAMENTO

carregarOpcoes();
