// Servido pelo Flask: usa a mesma origem. Aberto como arquivo: aponta para o backend local.
const API = window.location.protocol.startsWith('http') ? '' : 'http://localhost:5000';

const statusEl = document.getElementById('status');

function mostrarStatus(mensagem, erro = false) {
    statusEl.textContent = mensagem;
    statusEl.className = erro ? 'status erro' : 'status';
}

async function carregarDados() {
    try {
        const res = await fetch(`${API}/dados`);
        if (!res.ok) throw new Error(`servidor respondeu ${res.status}`);
        const dados = await res.json();
        const tbody = document.querySelector('#tabela tbody');
        tbody.replaceChildren();
        dados.forEach(row => {
            const tr = document.createElement('tr');
            // textContent, não innerHTML: o que foi digitado nunca vira código na página
            [row.data, row.unidade, row.meta, row.realizado].forEach(valor => {
                const td = document.createElement('td');
                td.textContent = valor;
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
        mostrarStatus(dados.length ? '' : 'Nenhum lançamento ainda.');
    } catch (e) {
        mostrarStatus(`Não consegui carregar os dados (${e.message}). O backend está rodando?`, true);
    }
}

document.getElementById('form-dados').addEventListener('submit', async (e) => {
    e.preventDefault();
    const form = e.target;
    const dados = {
        data: form.data.value,
        unidade: form.unidade.value.trim(),
        meta: parseFloat(form.meta.value),
        realizado: parseFloat(form.realizado.value),
    };
    try {
        const res = await fetch(`${API}/dados`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados)
        });
        const resposta = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(resposta.erro || `servidor respondeu ${res.status}`);
        form.reset();
        mostrarStatus('Lançamento salvo.');
        carregarDados();
    } catch (err) {
        mostrarStatus(`Não salvou: ${err.message}`, true);
    }
});

carregarDados();
