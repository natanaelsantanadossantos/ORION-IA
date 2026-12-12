"""Consultas sem efeitos colaterais usadas pelo terminal e pelo painel."""

from datetime import datetime

from agenda import FORMATO, fuso_agenda, listar_compromissos
from memoria import obter_nome
from modelo_local import LIMITE_PERGUNTA, classificar_consulta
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
    ("nome", ("meu nome", "qual e meu nome", "consultar nome"), "memória", consultar_nome),
    ("tarefas", ("tarefas", "tarefa", "tarefas listar", "tarefa listar",
      "minhas tarefas", "quais sao minhas tarefas"), "tarefas", consultar_tarefas),
    ("agenda", ("agenda", "agenda listar", "meus compromissos"), "agenda", consultar_agenda),
    ("hora", ("hora", "que horas sao"), "tempo", consultar_hora),
)


def responder_consulta(pergunta, *, admin_autenticado=False):
    texto = normalizar(pergunta.strip().rstrip(".?!").strip())
    for _, aliases, modulo, consultar in CONSULTAS:
        if texto in aliases:
            return modulo, consultar()
    partes = pergunta.split(maxsplit=1)
    if not partes or normalizar(partes[0]) != "perguntar":
        return None
    if not admin_autenticado:
        return "segurança", "Entre como administrador para usar o modelo local."
    pergunta_modelo = partes[1].strip() if len(partes) == 2 else ""
    if not 0 < len(pergunta_modelo) <= LIMITE_PERGUNTA or not pergunta_modelo.isprintable():
        return "sistema", "Use perguntar seguido de uma pergunta de até 200 caracteres."

    categoria = classificar_consulta(pergunta_modelo, tuple(item[0] for item in CONSULTAS))
    for intencao, _, modulo, consultar in CONSULTAS:
        if categoria == intencao:
            return modulo, consultar()
    return "sistema", "Use um comando direto: meu nome, tarefas, agenda ou hora."
