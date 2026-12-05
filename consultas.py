"""Consultas sem efeitos colaterais usadas pelo terminal e pelo painel."""

from datetime import datetime

from agenda import FORMATO, fuso_agenda, listar_compromissos
from memoria import obter_nome
from seguranca import normalizar
from tarefas import listar_tarefas


def consultar_nome():
    nome = obter_nome()
    return f"Seu nome é {nome}." if nome else "Você ainda não cadastrou seu nome."


def consultar_tarefas():
    linhas = []
    for identificador, titulo, concluida, prazo, prioridade in listar_tarefas():
        estado = "Concluída" if concluida else "Pendente"
        linha = f"#{identificador} — {estado} — {titulo}"
        if prazo:
            linha += f" — Prazo: {prazo}"
        if prioridade:
            rotulo = "média" if prioridade == "media" else prioridade
            linha += f" — Prioridade: {rotulo}"
        linhas.append(linha)
    return "\n".join(linhas) or "Você ainda não tem tarefas."


def consultar_agenda():
    fuso = fuso_agenda()
    linhas = [f"Agenda ({fuso.key})"]
    for identificador, titulo, inicio in listar_compromissos():
        horario = datetime.fromisoformat(inicio).astimezone(fuso).strftime(FORMATO)
        linhas.append(f"#{identificador} — {horario} — {titulo}")
    if len(linhas) == 1:
        linhas.append("Você ainda não tem compromissos.")
    return "\n".join(linhas)


def consultar_hora():
    return f"Agora são {datetime.now(fuso_agenda()):%H:%M:%S}."


CONSULTAS = (
    (("meu nome", "qual e meu nome", "consultar nome"), "memória", consultar_nome),
    (("tarefas", "tarefa", "tarefas listar", "tarefa listar",
      "minhas tarefas", "quais sao minhas tarefas"), "tarefas", consultar_tarefas),
    (("agenda", "agenda listar", "meus compromissos"), "agenda", consultar_agenda),
    (("hora", "que horas sao"), "tempo", consultar_hora),
)


def responder_consulta(pergunta):
    texto = normalizar(pergunta.strip().rstrip(".?!").strip())
    for aliases, modulo, consultar in CONSULTAS:
        if texto in aliases:
            return modulo, consultar()
    return None
