import sqlite3
from datetime import datetime

from agenda import (
    FORMATO, adicionar_compromisso, cancelar_compromisso, confirmar_lembrete,
    consultar_lembretes, definir_lembrete, fuso_agenda,
    interpretar_horario, listar_compromissos,
)
from interface import ativar_modulo
from memoria import CAMPOS, carregar_memoria, definir_dado, definir_nome, esquecer_dado
from seguranca import normalizar
from tarefas import (
    concluir_tarefa, criar_tarefa, definir_prazo, definir_prioridade, editar_tarefa,
    excluir_tarefa, listar_tarefas, validar_titulo,
)


def tratar_memoria(pergunta):
    palavras = pergunta.split()
    texto = normalizar(" ".join(palavras))
    comando, _, campo = texto.partition(" ")

    if texto in ("meu nome", "qual e meu nome"):
        comando, campo = "consultar", "nome"
    elif texto in ("minha cidade", "qual e minha cidade"):
        comando, campo = "consultar", "cidade"
    elif texto in ("meu trabalho", "qual e meu trabalho"):
        comando, campo = "consultar", "trabalho"
    elif texto.startswith("meu nome e "):
        ativar_modulo("memória")
        nome = " ".join(palavras[3:])
        if definir_nome(nome):
            print(f"ORION: Prazer, {nome}. Vou lembrar do seu nome.")
        else:
            print("ORION: Não consegui salvar seu nome.")
        return True

    if texto == "consultar memoria":
        ativar_modulo("memória")
        memoria = carregar_memoria()
        for chave in CAMPOS:
            print(f"ORION: {chave.capitalize()}: {memoria.get(chave) or 'não informado'}")
    elif comando == "consultar" and campo in CAMPOS:
        ativar_modulo("memória")
        valor = carregar_memoria().get(campo)
        if campo == "nome" and valor:
            print(f"ORION: Seu nome é {valor}.")
        else:
            print(f"ORION: {campo.capitalize()}: {valor or 'não informado'}")
    elif comando == "esquecer" and campo in CAMPOS:
        ativar_modulo("memória")
        if esquecer_dado(campo):
            print(f"ORION: Removi o dado de {campo} da memória.")
        else:
            print("ORION: Não consegui alterar a memória.")
    elif comando in ("lembrar", "corrigir"):
        ativar_modulo("memória")
        if len(palavras) < 3 or normalizar(palavras[1]) not in CAMPOS:
            print(f"ORION: Use {comando} nome|cidade|trabalho seguido do valor.")
        elif definir_dado(normalizar(palavras[1]), " ".join(palavras[2:])):
            print(f"ORION: Salvei {normalizar(palavras[1])} na memória.")
        else:
            print("ORION: Não consegui salvar esse dado.")
    else:
        return False
    return True


def tratar_tarefas(pergunta):
    partes = pergunta.split(maxsplit=2)
    if normalizar(partes[0]) not in ("tarefa", "tarefas"):
        return False

    ativar_modulo("tarefas")
    try:
        acao = normalizar(partes[1]) if len(partes) > 1 else "listar"
        argumento = partes[2] if len(partes) > 2 else ""
        if acao == "listar" and not argumento:
            tarefas = listar_tarefas()
            if not tarefas:
                print("ORION: Você ainda não tem tarefas.")
            for identificador, titulo, concluida, prazo, prioridade in tarefas:
                estado = "Concluída" if concluida else "Pendente"
                linha = f"ORION: #{identificador} — {estado} — {titulo}"
                if prazo:
                    linha += f" — Prazo: {prazo}"
                if prioridade:
                    rotulo = "média" if prioridade == "media" else prioridade
                    linha += f" — Prioridade: {rotulo}"
                print(linha)
        elif acao == "criar":
            identificador = criar_tarefa(argumento)
            print(f"ORION: Tarefa #{identificador} criada.")
        elif acao in ("prazo", "prioridade"):
            campos = argumento.split(maxsplit=1)
            if len(campos) != 2:
                raise ValueError(f"Use tarefa {acao} <número> <valor ou limpar>.")
            identificador = ler_identificador(campos[0])
            valor = normalizar(campos[1])
            valor = None if valor == "limpar" else valor
            definir = definir_prazo if acao == "prazo" else definir_prioridade
            if definir(identificador, valor):
                print(f"ORION: Tarefa #{identificador} atualizada.")
            else:
                print(f"ORION: Tarefa #{identificador} não encontrada.")
        elif acao in ("editar", "concluir", "excluir"):
            campos = argumento.split(maxsplit=1)
            identificador = ler_identificador(campos[0] if campos else "")
            if acao == "editar":
                alterada = editar_tarefa(identificador, campos[1] if len(campos) == 2 else "")
                resultado = "editada"
            elif len(campos) > 1:
                raise ValueError(f"Use tarefa {acao} seguida apenas pelo número da tarefa.")
            elif acao == "concluir":
                alterada = concluir_tarefa(identificador)
                resultado = "concluída"
            else:
                alterada = excluir_tarefa(identificador)
                resultado = "excluída"
            if alterada:
                print(f"ORION: Tarefa #{identificador} {resultado}.")
            else:
                print(f"ORION: Tarefa #{identificador} não encontrada.")
        else:
            print("ORION: Use tarefas ou tarefa criar, editar, concluir, excluir, prazo ou prioridade.")
    except ValueError as erro:
        print(f"ORION: {erro}")
    except (OSError, sqlite3.Error):
        print("ORION: Não consegui acessar as tarefas neste ambiente.")
    return True


def ler_identificador(texto):
    numero = texto.removeprefix("#")
    if numero.isascii() and numero.isdecimal() and len(numero) <= 19:
        identificador = int(numero)
        if 0 < identificador <= 2**63 - 1:
            return identificador
    raise ValueError("Informe um número válido da lista.")


def tratar_agenda(pergunta):
    partes = pergunta.split(maxsplit=2)
    if normalizar(partes[0]) != "agenda":
        return False

    ativar_modulo("agenda")
    acao = normalizar(partes[1]) if len(partes) > 1 else "listar"
    argumento = partes[2] if len(partes) > 2 else ""
    try:
        if acao == "listar" and not argumento:
            fuso = fuso_agenda()
            compromissos = listar_compromissos()
            print(f"ORION: Agenda ({fuso.key})")
            if not compromissos:
                print("ORION: Você ainda não tem compromissos.")
            for identificador, titulo, inicio in compromissos:
                horario = datetime.fromisoformat(inicio).astimezone(fuso).strftime(FORMATO)
                print(f"ORION: #{identificador} — {horario} — {titulo}")
        elif acao == "lembretes" and not argumento:
            mostrar_lembretes()
        elif acao == "lembrete":
            campos = argumento.split()
            if (
                len(campos) != 2 or not campos[1].isascii()
                or not campos[1].isdecimal() or len(campos[1]) > 10
            ):
                raise ValueError("Use agenda lembrete <número> <minutos de antecedência>.")
            identificador = ler_identificador(campos[0])
            minutos = int(campos[1])
            resposta = input(
                f"Registrar aviso para #{identificador}, com {minutos} min de antecedência? [s/N] "
            )
            if normalizar(resposta) not in ("s", "sim"):
                print("ORION: O lembrete não foi alterado.")
            elif definir_lembrete(identificador, minutos):
                print(f"ORION: Lembrete do compromisso #{identificador} registrado.")
            else:
                print(f"ORION: Compromisso #{identificador} não encontrado.")
        elif acao == "visto":
            identificador = ler_identificador(argumento)
            if confirmar_lembrete(identificador):
                print(f"ORION: Lembrete #{identificador} marcado como visto.")
            else:
                print(f"ORION: Não há lembrete pendente para #{identificador}.")
        elif acao == "criar":
            campos = argumento.split(maxsplit=2)
            if len(campos) != 3:
                raise ValueError("Use agenda criar AAAA-MM-DD HH:MM <título>.")
            data_hora = " ".join(campos[:2])
            titulo = validar_titulo(campos[2])
            fuso = fuso_agenda()
            instante = interpretar_horario(data_hora, fuso)
            resposta = input(f'Confirmar "{titulo}" em {data_hora} ({fuso.key})? [s/N] ')
            if normalizar(resposta) in ("s", "sim"):
                identificador = adicionar_compromisso(titulo, instante)
                print(f"ORION: Compromisso #{identificador} registrado.")
            else:
                print("ORION: O compromisso não foi criado.")
        elif acao == "cancelar":
            identificador = ler_identificador(argumento)
            compromisso = next(
                (item for item in listar_compromissos() if item[0] == identificador), None
            )
            if compromisso is None:
                print(f"ORION: Compromisso #{identificador} não encontrado.")
            else:
                resposta = input(f'Cancelar #{identificador} "{compromisso[1]}"? [s/N] ')
                if normalizar(resposta) not in ("s", "sim"):
                    print("ORION: O compromisso foi mantido.")
                elif cancelar_compromisso(identificador):
                    print(f"ORION: Compromisso #{identificador} cancelado.")
                else:
                    print(f"ORION: Compromisso #{identificador} não encontrado.")
        else:
            print("ORION: Use agenda, agenda criar, agenda cancelar ou agenda lembretes.")
    except ValueError as erro:
        print(f"ORION: {erro}")
    except (OSError, sqlite3.Error):
        print("ORION: Não consegui acessar a agenda neste ambiente.")
    return True



def mostrar_lembretes(*, ao_iniciar=False):
    try:
        lembretes = consultar_lembretes()
        if not lembretes:
            if not ao_iniciar:
                print("ORION: Nenhum lembrete pendente.")
            return
        fuso = fuso_agenda()
        agora = datetime.now(fuso)
        for identificador, titulo, inicio in lembretes:
            horario = datetime.fromisoformat(inicio).astimezone(fuso)
            estado = "Horário já alcançado" if horario <= agora else "Próximo compromisso"
            print(
                f"ORION: Lembrete #{identificador} — {estado} — "
                f"{horario.strftime(FORMATO)} ({fuso.key}) — {titulo}"
            )
        print("ORION: Use agenda visto <número> para confirmar a leitura.")
    except (OSError, sqlite3.Error, ValueError):
        print("ORION: Não consegui consultar os lembretes neste ambiente.")
