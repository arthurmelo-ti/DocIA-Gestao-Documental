
const formulario = document.getElementById("form-consulta");

const campoPergunta = document.getElementById("pergunta");
const botaoEnviar = document.getElementById("btn-enviar");
const resultado = document.getElementById("resultado");


// EXIBIR MENSAGENS

function mostrarMensagem(mensagem) {

    resultado.replaceChildren();

    const texto = document.createElement("p");
    texto.textContent = mensagem;

    resultado.appendChild(texto);
}


// EXIBIR RESPOSTA DA IA E FONTES

function mostrarResultados(dados) {

    resultado.replaceChildren();

    // CARTÃO DA RESPOSTA

    const cartaoIA = document.createElement("article");
    cartaoIA.className = "resposta-ia-cartao";

    const tituloIA = document.createElement("h2");
    tituloIA.textContent = "🤖 Resposta do DocIA";

    const textoIA = document.createElement("p");
    textoIA.className = "resposta-ia-texto";
    textoIA.textContent = dados.resposta_ia;

    cartaoIA.appendChild(tituloIA);
    cartaoIA.appendChild(textoIA);

    resultado.appendChild(cartaoIA);


    // VERIFICAR FONTES

    const trechos = dados.resultados;

    if (!Array.isArray(trechos) || trechos.length === 0) {
        return;
    }


    // TÍTULO DAS FONTES

    const tituloFontes = document.createElement("h2");
    tituloFontes.className = "resultado-titulo";

    tituloFontes.textContent = "📚 Fontes consultadas";

    resultado.appendChild(tituloFontes);


    // CRIAR CARTÕES DOS DOCUMENTOS

    for (const [indice, item] of trechos.entries()) {

        const cartao = document.createElement("article");
        cartao.className = "resultado-cartao";

        // NOME DO DOCUMENTO

        const documento = document.createElement("span");
        documento.className = "resultado-documento";

        documento.textContent =
            "📄 " + item.titulo + " — Versão " + item.versao;


        // PÁGINA E IDENTIFICADOR DA FONTE

        const pagina = document.createElement("h3");
        pagina.className = "resultado-pagina";

        pagina.textContent =
            `Fonte ${indice + 1} — Página ${item.pagina}`;


        // TRECHO ORIGINAL

        const texto = document.createElement("p");
        texto.className = "resultado-trecho";

        texto.textContent = item.trecho;


        // MONTAR CARTÃO

        cartao.appendChild(documento);
        cartao.appendChild(pagina);
        cartao.appendChild(texto);

        // LINK PARA ABRIR O PDF ORIGINAL
        const linkPDF = document.createElement("a");

        linkPDF.href = `/api/documentos/${item.id_documento}/arquivo`;
        linkPDF.target = "_blank";
        linkPDF.rel = "noopener noreferrer";
        linkPDF.textContent = "📄 Abrir documento original";
        linkPDF.className = "resultado-link-pdf";

        cartao.appendChild(linkPDF);

        // ADICIONAR CARTÃO À PÁGINA
        resultado.appendChild(cartao);
    }
}

// ENVIAR PERGUNTA AO BACKEND

formulario.addEventListener("submit", async function(evento) {

    evento.preventDefault();

    const pergunta = campoPergunta.value.trim();

    if (!pergunta) {
        mostrarMensagem("Digite uma pergunta válida.");
        return;
    }

    botaoEnviar.disabled = true;
    botaoEnviar.textContent = "DocIA está pensando...";

    mostrarMensagem("🤖 Consultando documentos e gerando resposta...");

    try {

        const resposta = await fetch("/api/consultas", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                pergunta: pergunta
            })

        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(
                dados.erro || "Erro ao consultar o DocIA."
            );
        }

        mostrarResultados(dados);

    } catch (erro) {

        mostrarMensagem("Erro: " + erro.message);

    } finally {

        botaoEnviar.disabled = false;
        botaoEnviar.textContent = "Enviar pergunta →";

    }

});
