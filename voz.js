"use strict";

const controles = document.querySelector("#controles-voz");
if (controles) {
  const campo = document.querySelector("#comando-orion");
  const ditar = document.querySelector("#ditar-orion");
  const parar = document.querySelector("#parar-orion");
  const ouvir = document.querySelector("#ouvir-orion");
  const estado = document.querySelector("#estado-voz");
  const resposta = document.querySelector("#resposta-orion");
  const Reconhecimento = window.SpeechRecognition || window.webkitSpeechRecognition;
  let gravacao;

  controles.hidden = false;
  if (!Reconhecimento || !("processLocally" in Reconhecimento.prototype) ||
      typeof Reconhecimento.available !== "function") {
    ditar.disabled = true;
    estado.textContent = "Ditado local indisponível neste navegador. Use o campo de texto.";
  }

  ditar.addEventListener("click", async () => {
    ditar.disabled = true;
    try {
      const opcoes = { langs: ["pt-BR"], processLocally: true };
      const disponibilidade = await Reconhecimento.available(opcoes);
      if (disponibilidade !== "available") {
        estado.textContent = "O ditado precisa do pacote local de português do Brasil.";
        if (disponibilidade !== "downloadable" || !Reconhecimento.install ||
            !window.confirm("Baixar o pacote de idioma para reconhecer voz no dispositivo?") ||
            !await Reconhecimento.install(opcoes)) {
          ditar.disabled = false;
          return;
        }
      }

      gravacao = new Reconhecimento();
      gravacao.lang = "pt-BR";
      gravacao.processLocally = true;
      gravacao.onstart = () => {
        parar.hidden = false;
        estado.textContent = "Microfone ativo. Fale agora.";
      };
      gravacao.onresult = (evento) => {
        campo.value = evento.results[0][0].transcript;
        estado.textContent = "Confira o comando antes de tocar em Consultar.";
      };
      gravacao.onerror = () => {
        estado.textContent = "Ditado indisponível. Digite seu comando para continuar.";
      };
      gravacao.onend = () => {
        if (estado.textContent === "Microfone ativo. Fale agora.") {
          estado.textContent = "Gravação encerrada.";
        }
        parar.hidden = true;
        ditar.disabled = false;
        gravacao = undefined;
      };
      gravacao.start();
    } catch {
      ditar.disabled = false;
      parar.hidden = true;
      estado.textContent = "Não foi possível iniciar o ditado local.";
    }
  });

  parar.addEventListener("click", () => gravacao?.abort());

  if (resposta && "speechSynthesis" in window) {
    ouvir.hidden = false;
    ouvir.addEventListener("click", () => {
      const sintetizador = window.speechSynthesis;
      if (sintetizador.speaking) {
        sintetizador.cancel();
        ouvir.textContent = "Ouvir resposta";
        return;
      }
      const voz = sintetizador.getVoices().find(
        (opcao) => opcao.localService && /^pt(?:-|$)/i.test(opcao.lang)
      );
      if (!voz) {
        estado.textContent = "Voz local em português indisponível. Leia a resposta na tela.";
        return;
      }
      const frase = new SpeechSynthesisUtterance(resposta.textContent);
      frase.voice = voz;
      frase.lang = voz.lang;
      frase.onend = frase.onerror = () => { ouvir.textContent = "Ouvir resposta"; };
      ouvir.textContent = "Parar áudio";
      sintetizador.speak(frase);
    });
  }
}
