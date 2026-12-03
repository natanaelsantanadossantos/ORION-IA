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
