fetch("/api/status")
    .then(resposta => resposta.json())
    .then(dados => {
        console.log("Resposta do Python:", dados);
    })
    .catch(erro => {
        console.error("Erro ao conectar com a API:", erro);
    });

fetch("/api/consultas", {
    method: "POST",

    headers: {
        "Content-Type": "application/json"
    },

    body: JSON.stringify({
        pergunta: "Como configurar o Outlook?"
    })
})
.then(resposta => {
    if (!resposta.ok) {
        throw new Error(`Erro HTTP: ${resposta.status}`);
    }

    return resposta.json();
})
.then(dados => {
    console.log("Resposta do POST:", dados);
})
.catch(erro => {
    console.error("Erro ao enviar pergunta:", erro);
});