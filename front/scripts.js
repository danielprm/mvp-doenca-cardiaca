"use strict";

// Endereço da API (Flask rodando localmente).
const URL_API = "http://127.0.0.1:5000/predicao";

// Campos numéricos e quais deles podem ficar vazios (viram null no JSON).
const CAMPOS_INTEIROS = ["Age", "RestingBP", "Cholesterol", "FastingBS", "MaxHR"];
const CAMPOS_OPCIONAIS = ["RestingBP", "Cholesterol"];
const CAMPOS_DECIMAIS = ["Oldpeak"];

const EXEMPLO = {
  Age: 54, Sex: "M", ChestPainType: "ASY", RestingBP: 140, Cholesterol: 239,
  FastingBS: 0, RestingECG: "Normal", MaxHR: 160, ExerciseAngina: "N",
  Oldpeak: 1.2, ST_Slope: "Flat",
};

const formulario = document.getElementById("formulario");
const botaoPrever = document.getElementById("btn-prever");
const botaoExemplo = document.getElementById("btn-exemplo");
const areaResultado = document.getElementById("resultado");

/** Lê o formulário e monta o JSON esperado pela API. */
function lerFormulario() {
  const dados = {};
  for (const campo of formulario.elements) {
    if (!campo.name) continue;
    const valor = campo.value.trim();
    if (CAMPOS_OPCIONAIS.includes(campo.name) && valor === "") {
      dados[campo.name] = null; // não medido
    } else if (CAMPOS_INTEIROS.includes(campo.name)) {
      dados[campo.name] = valor === "" ? null : parseInt(valor, 10);
    } else if (CAMPOS_DECIMAIS.includes(campo.name)) {
      dados[campo.name] = valor === "" ? null : parseFloat(valor);
    } else {
      dados[campo.name] = valor;
    }
  }
  return dados;
}

/** Mostra o resultado (ou erro) na tela, sem usar innerHTML com dados externos. */
function mostrar(classeCss, titulo, texto, itens = []) {
  areaResultado.className = `resultado ${classeCss}`;
  areaResultado.replaceChildren();

  const h = document.createElement("p");
  h.className = "titulo";
  h.textContent = titulo;
  areaResultado.appendChild(h);

  if (texto) {
    const p = document.createElement("p");
    p.textContent = texto;
    areaResultado.appendChild(p);
  }
  if (itens.length) {
    const ul = document.createElement("ul");
    for (const item of itens) {
      const li = document.createElement("li");
      li.textContent = item;
      ul.appendChild(li);
    }
    areaResultado.appendChild(ul);
  }
  areaResultado.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

/** Envia os dados à API e exibe o resultado. */
async function prever(evento) {
  evento.preventDefault();

  if (!formulario.checkValidity()) {
    formulario.reportValidity(); // mostra qual campo está faltando/inválido
    return;
  }

  botaoPrever.disabled = true;
  botaoPrever.textContent = "Analisando...";
  try {
    const resposta = await fetch(URL_API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerFormulario()),
    });
    const corpo = await resposta.json().catch(() => ({}));

    if (resposta.ok) {
      const doente = corpo.classe === 1;
      mostrar(doente ? "doenca" : "normal", corpo.diagnostico,
        doente ? "O modelo indica probabilidade de doença cardíaca."
               : "O modelo não indica doença cardíaca.");
    } else if (resposta.status === 422) {
      mostrar("erro", "Dados inválidos", "Corrija os campos abaixo e tente de novo:",
        corpo.detalhes || []);
    } else {
      mostrar("erro", "Erro no servidor", "Não foi possível concluir a predição. Tente novamente.");
    }
  } catch (erro) {
    mostrar("erro", "Servidor fora do ar",
      "Não consegui falar com a API. Verifique se ela está rodando em " + URL_API + ".");
  } finally {
    botaoPrever.disabled = false;
    botaoPrever.textContent = "Prever";
  }
}

/** Preenche o formulário com um paciente de exemplo. */
function preencherExemplo() {
  for (const [nome, valor] of Object.entries(EXEMPLO)) {
    formulario.elements[nome].value = valor;
  }
}

formulario.addEventListener("submit", prever);
botaoExemplo.addEventListener("click", preencherExemplo);
formulario.addEventListener("reset", () => areaResultado.classList.add("oculto"));
