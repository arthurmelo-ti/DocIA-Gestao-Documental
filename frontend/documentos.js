async function carregarDocumentos() {

    const lista = document.getElementById("lista-documentos");
    const status = document.getElementById("status-documentos");

    try {
        const resposta = await fetch("/api/documentos");

        if (!resposta.ok) {
            throw new Error("Não foi possível consultar os documentos.");
        }

        const dados = await resposta.json();

        lista.replaceChildren();

        status.textContent =
            `${dados.documentos.length} documento(s) encontrado(s).`;

        for (const documento of dados.documentos) {

            const card = document.createElement("article");
            card.className = "documento-card";

            const titulo = document.createElement("h2");
            titulo.textContent = documento.titulo;

            const detalhes = document.createElement("p");
            detalhes.textContent =
                `Setor: ${documento.setor} | Categoria: ${documento.categoria}`;

            const versao = document.createElement("span");
            versao.textContent =
                `Versão: ${documento.numero_versao ?? "Não definida"}`;

            card.append(titulo, detalhes, versao);

            lista.appendChild(card);
        }

    } catch (erro) {
        status.textContent = erro.message;
    }
}

carregarDocumentos();