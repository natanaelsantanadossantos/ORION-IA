"use strict";

const controles = document.querySelector("#controles-voz");
if (controles) {
  const campo = document.querySelector("#comando-orion");
  const ditar = document.querySelector("#ditar-orion");
  const ditarNavegador = document.querySelector("#ditar-navegador");
  const parar = document.querySelector("#parar-orion");
  const ouvir = document.querySelector("#ouvir-orion");
  const estado = document.querySelector("#estado-voz");
  const resposta = document.querySelector("#resposta-orion");
  const Reconhecimento = window.SpeechRecognition || window.webkitSpeechRecognition;
  const temDitadoLocal = Reconhecimento &&
    "processLocally" in Reconhecimento.prototype &&
    typeof Reconhecimento.available === "function";
  let gravacao;

  function desbloquearMicrofone() {
    ditar.disabled = !temDitadoLocal;
    ditarNavegador.disabled = false;
    parar.hidden = true;
    gravacao = undefined;
  }

  function iniciarDitado(local) {
    ditar.disabled = true;
    ditarNavegador.disabled = true;
    gravacao = new Reconhecimento();
    gravacao.lang = "pt-BR";
    if ("processLocally" in gravacao) {
      gravacao.processLocally = local;
    }
    gravacao.onstart = () => {
      parar.hidden = false;
      estado.textContent = "Microfone ativo. Fale agora.";
    };
    gravacao.onresult = (evento) => {
      campo.value = evento.results[0][0].transcript;
      estado.textContent = "Confira o comando antes de tocar em Consultar.";
    };
    gravacao.onerror = (evento) => {
      estado.textContent = ["not-allowed", "service-not-allowed"].includes(evento.error)
        ? "O navegador bloqueou o microfone. Confira a permissão deste site."
        : "Não foi possível concluir o ditado. Use o teclado para continuar.";
      desbloquearMicrofone();
    };
    gravacao.onend = () => {
      if (estado.textContent === "Microfone ativo. Fale agora.") {
        estado.textContent = "Gravação encerrada.";
      }
      desbloquearMicrofone();
    };
    gravacao.start();
  }

  controles.hidden = false;
  ditar.disabled = !temDitadoLocal;
  ditarNavegador.hidden = !Reconhecimento;
  if (!temDitadoLocal) {
    estado.textContent = Reconhecimento
      ? "Ditado local indisponível. Você pode usar o ditado do navegador ou digitar."
      : "Este navegador não oferece ditado ao Orion. Use o teclado.";
  }

  ditar.addEventListener("click", async () => {
    ditar.disabled = true;
    ditarNavegador.disabled = true;
    try {
      const opcoes = { langs: ["pt-BR"], processLocally: true };
      const disponibilidade = await Reconhecimento.available(opcoes);
      if (disponibilidade !== "available") {
        estado.textContent = "O ditado local precisa do pacote de português do Brasil.";
        if (disponibilidade !== "downloadable" || !Reconhecimento.install ||
            !window.confirm("Baixar o pacote de idioma para reconhecer voz no dispositivo?") ||
            !await Reconhecimento.install(opcoes)) {
          desbloquearMicrofone();
          return;
        }
        estado.textContent = "Pacote instalado. Toque em Ditar comando para começar.";
        desbloquearMicrofone();
        return;
      }
      iniciarDitado(true);
    } catch {
      desbloquearMicrofone();
      estado.textContent = "Não foi possível iniciar o ditado local.";
    }
  });

  ditarNavegador.addEventListener("click", () => {
    if (!Reconhecimento || gravacao) return;
    if (!window.confirm("O navegador pode enviar o áudio desta gravação ao serviço de voz dele. Autoriza o ditado agora?")) {
      return;
    }
    try {
      iniciarDitado(false);
    } catch {
      desbloquearMicrofone();
      estado.textContent = "Não foi possível iniciar o ditado do navegador.";
    }
  });

  parar.addEventListener("click", () => gravacao?.abort());

  if (resposta && "speechSynthesis" in window) {
    ouvir.hidden = false;
    ouvir.addEventListener("click", () => {
      const sintetizador = window.speechSynthesis;
      if (sintetizador.speaking || sintetizador.pending) {
        sintetizador.cancel();
        ouvir.textContent = "Ouvir resposta";
        return;
      }
      const vozes = sintetizador.getVoices().filter((opcao) => /^pt(?:-|$)/i.test(opcao.lang));
      const voz = vozes.find((opcao) => opcao.localService && opcao.lang === "pt-BR") ||
        vozes.find((opcao) => opcao.localService);
      if (!voz && !window.confirm(
        "Nenhuma voz local em português está disponível. Autoriza usar a voz padrão do navegador, que pode enviar o texto desta resposta ao serviço de voz dele?"
      )) return;

      const frase = new SpeechSynthesisUtterance(resposta.textContent);
      if (voz || vozes[0]) frase.voice = voz || vozes[0];
      frase.lang = frase.voice?.lang || "pt-BR";
      frase.onend = () => { ouvir.textContent = "Ouvir resposta"; };
      frase.onerror = () => {
        ouvir.textContent = "Ouvir resposta";
        estado.textContent = "Não foi possível reproduzir o áudio. Confira a saída de som do aparelho.";
      };
      ouvir.textContent = "Parar áudio";
      sintetizador.speak(frase);
    });
  }
}
