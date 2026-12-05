const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");

const script = fs.readFileSync(path.join(__dirname, "..", "voz.js"), "utf8");

function carregar(window) {
  const elementos = new Map();
  const document = {
    querySelector(seletor) {
      if (!elementos.has(seletor)) {
        elementos.set(seletor, {
          textContent: "",
          addEventListener(evento, callback) { this[evento] = callback; },
        });
      }
      return elementos.get(seletor);
    },
  };
  vm.runInNewContext(script, { window, document, SpeechSynthesisUtterance: class {} });
  return elementos;
}

test("oferece texto se o navegador não suporta ditado local", () => {
  class ReconhecimentoRemoto {}
  const elementos = carregar({ SpeechRecognition: ReconhecimentoRemoto });
  assert.equal(elementos.get("#ditar-orion").disabled, true);
  assert.match(elementos.get("#estado-voz").textContent, /indisponível/);
});

test("ditado local inicia só por clique e deixa o comando para revisão", async () => {
  let gravacao;
  class Reconhecimento {
    static async available(opcoes) {
      assert.equal(opcoes.processLocally, true);
      assert.equal(opcoes.langs[0], "pt-BR");
      return "available";
    }
    start() {
      assert.equal(this.processLocally, true);
      gravacao = this;
      this.onstart();
    }
    abort() { this.onend(); }
  }
  Reconhecimento.prototype.processLocally = false;
  const elementos = carregar({ SpeechRecognition: Reconhecimento });
  assert.equal(gravacao, undefined);
  await elementos.get("#ditar-orion").click();
  assert.equal(elementos.get("#parar-orion").hidden, false);
  gravacao.onresult({ results: [[{ transcript: "minhas tarefas" }]] });
  assert.equal(elementos.get("#comando-orion").value, "minhas tarefas");
  assert.match(elementos.get("#estado-voz").textContent, /Confira o comando/);
  elementos.get("#parar-orion").click();
  assert.equal(elementos.get("#parar-orion").hidden, true);
});

test("ditado do navegador só é iniciado com autorização", () => {
  let permitido = false;
  let iniciou = false;
  class Reconhecimento {
    start() { iniciou = true; }
  }
  const elementos = carregar({ SpeechRecognition: Reconhecimento, confirm: () => permitido });
  const botao = elementos.get("#ditar-navegador");
  assert.equal(botao.hidden, false);
  botao.click();
  assert.equal(iniciou, false);
  permitido = true;
  botao.click();
  assert.equal(iniciou, true);
});

test("leitura com voz padrão só é iniciada com autorização", () => {
  let permitido = false;
  let fala;
  const elementos = carregar({
    confirm: () => permitido,
    speechSynthesis: {
      getVoices: () => [],
      speak: (frase) => { fala = frase; },
    },
  });
  const botao = elementos.get("#ouvir-orion");
  botao.click();
  assert.equal(fala, undefined);
  permitido = true;
  botao.click();
  assert.equal(fala.lang, "pt-BR");
});
