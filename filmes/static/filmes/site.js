const selecionar = seletor => document.querySelector(seletor);
const cards = document.querySelectorAll(".cartaz");
let categoria = "";


function normalizar(texto) {
    return texto.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

function filtrar() {
    const busca = normalizar(selecionar("#busca").value.trim());
    let total = 0;
    for (const card of cards) {
        const titulo = normalizar(card.querySelector("b").textContent);
        card.hidden = !titulo.includes(busca) || (categoria !== "" && categoria !== card.dataset.categoria);
        if (!card.hidden) total++;
    }
    selecionar("#vazio").hidden = total > 0;
}

if (selecionar(".grade")) {
    selecionar("#busca").oninput = filtrar;
    selecionar(".pesquisa").onsubmit = evento => {
        evento.preventDefault();
        filtrar();
        selecionar(".linha").scrollIntoView();
    };
    filtrar();
}
for (const aba of document.querySelectorAll("nav button")) {
    aba.onclick = () => {
        selecionar("nav [aria-pressed=true]").setAttribute("aria-pressed", "false");
        aba.setAttribute("aria-pressed", "true");
        categoria = aba.dataset.tipo;
        filtrar();
    };
}

function abrir(id) {
    selecionar("dialog[open]")?.close();
    const aviso = selecionar("#" + id + " output");
    if (aviso) aviso.textContent = "";
    if (id === "novo") selecionar("#novo [name=titulo]").value = selecionar("#busca").value;
    selecionar("#" + id).showModal();
}

document.querySelectorAll("[data-abrir]").forEach(b => b.onclick = () => abrir(b.dataset.abrir));
document.querySelectorAll(".fechar").forEach(b => b.onclick = () => b.closest("dialog").close());

async function enviar(url, dados) {
    const arquivo = dados instanceof FormData;
    const headers = {"X-CSRFToken": selecionar("[name=csrfmiddlewaretoken]").value};
    if (!arquivo) headers["Content-Type"] = "application/json";
    const resposta = await fetch(url, {
        method: "POST", headers, body: arquivo ? dados : JSON.stringify(dados)
    });
    if (resposta.status === 403) throw new Error("Sessão expirada. Atualize a página.");
    const info = await resposta.json();
    if (!resposta.ok) {
        throw new Error(info.erro || Object.values(info.erros || {}).flat().join(" ") || "Confira os dados.");
    }
    return info;
}

const atualizar = selecionar("#atualizar");
if (atualizar) atualizar.onclick = evento => {
    evento.preventDefault();
    location.reload();
};

for (const form of document.querySelectorAll("form[data-url]")) {
    form.onsubmit = async evento => {
        evento.preventDefault();
        const botao = form.querySelector("button");
        const aviso = (form.closest("dialog") || form).querySelector("output");
        aviso.textContent = "";
        botao.disabled = true;
        try {
            const url = form.dataset.url;
            const campos = new FormData(form);
            const dados = Object.fromEntries(campos);
            delete dados.csrfmiddlewaretoken;
            if (dados.confirmar !== undefined && dados.confirmar !== dados.senha) {
                throw new Error("As senhas precisam ser iguais.");
            }
            delete dados.confirmar;
            if (dados.nota) dados.nota = Number(dados.nota);
            if (dados.resposta_a) dados.resposta_a = Number(dados.resposta_a);
            const resultado = await enviar(url, url === "/movies/" ? campos : dados);
            if (url === "/auth/register/") {
                form.reset();
                abrir("login");
                selecionar("#login input[name=email]").value = dados.email;
                selecionar("#login output").textContent = "Conta criada. Entre com sua senha.";
            } else if (url === "/movies/") {
                location.assign("/filme/" + resultado.id + "/");
            } else {
                if (form.classList.contains("mensagem")) {
                    form.reset();
                    location.hash = "c" + resultado.id;
                }
                location.reload();
            }
        } catch (erro) {
            aviso.textContent = erro instanceof SyntaxError ? "Não foi possível concluir. Atualize a página." : erro.message;
        } finally {
            botao.disabled = false;
        }
    };
}
