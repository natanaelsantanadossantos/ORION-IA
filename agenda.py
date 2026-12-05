"""Agenda privada com compromissos persistentes e fuso horário configurável."""

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from banco_local import abrir_banco


ARQUIVO_AGENDA = Path(__file__).resolve().with_name("agenda.local.sqlite3")
FORMATO = "%Y-%m-%d %H:%M"


def fuso_agenda():
    try:
        return ZoneInfo(os.environ.get("ORION_FUSO_HORARIO", "America/Sao_Paulo"))
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Configure um fuso IANA válido em ORION_FUSO_HORARIO.") from None


def interpretar_horario(data_hora, fuso):
    try:
        local = datetime.strptime(data_hora, FORMATO)
        if local.isoformat(sep=" ", timespec="minutes") != data_hora:
            raise ValueError
    except ValueError:
        raise ValueError("Use uma data e hora válidas no formato AAAA-MM-DD HH:MM.") from None

    instantes = set()
    for dobra in (0, 1):
        utc = local.replace(tzinfo=fuso, fold=dobra).astimezone(UTC)
        if utc.astimezone(fuso).replace(tzinfo=None) == local:
            instantes.add(utc)
    if len(instantes) != 1:
        raise ValueError("Esse horário é inexistente ou ambíguo no fuso configurado.")
    return instantes.pop()


def adicionar_compromisso(titulo, instante):
    with abrir_banco(ARQUIVO_AGENDA, "agenda", gravar=True) as banco:
        banco.execute("""
            CREATE TABLE IF NOT EXISTS compromissos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                inicio TEXT NOT NULL
            )
        """)
        return banco.execute(
            "INSERT INTO compromissos (titulo, inicio) VALUES (?, ?)",
            (titulo, instante.astimezone(UTC).isoformat()),
        ).lastrowid


def listar_compromissos():
    if not ARQUIVO_AGENDA.exists() and not ARQUIVO_AGENDA.is_symlink():
        return []
    with abrir_banco(ARQUIVO_AGENDA, "agenda") as banco:
        if not banco.execute("PRAGMA table_info(compromissos)").fetchone():
            return []
        return banco.execute(
            "SELECT id, titulo, inicio FROM compromissos ORDER BY inicio, id"
        ).fetchall()


def cancelar_compromisso(identificador):
    with abrir_banco(ARQUIVO_AGENDA, "agenda", gravar=True) as banco:
        return banco.execute("DELETE FROM compromissos WHERE id = ?", (identificador,)).rowcount > 0



def definir_lembrete(identificador, minutos):
    if not ARQUIVO_AGENDA.exists() and not ARQUIVO_AGENDA.is_symlink():
        return False
    with abrir_banco(ARQUIVO_AGENDA, "agenda", gravar=True) as banco:
        colunas = {item[1] for item in banco.execute("PRAGMA table_info(compromissos)")}
        if not colunas:
            return False
        item = banco.execute(
            "SELECT inicio FROM compromissos WHERE id = ?", (identificador,)
        ).fetchone()
        if item is None:
            return False
        try:
            aviso = datetime.fromisoformat(item[0]) - timedelta(minutes=minutos)
        except OverflowError:
            raise ValueError("A antecedência excede o intervalo de datas da agenda.") from None
        if "lembrete" not in colunas:
            banco.execute("ALTER TABLE compromissos ADD COLUMN lembrete TEXT")
        banco.execute(
            "UPDATE compromissos SET lembrete = ? WHERE id = ?",
            (aviso.isoformat(), identificador),
        )
        return True


def consultar_lembretes():
    if not ARQUIVO_AGENDA.exists() and not ARQUIVO_AGENDA.is_symlink():
        return []
    with abrir_banco(ARQUIVO_AGENDA, "agenda") as banco:
        if not tem_lembretes(banco):
            return []
        return banco.execute(
            "SELECT id, titulo, inicio FROM compromissos "
            "WHERE lembrete <= ? ORDER BY lembrete, id",
            (datetime.now(UTC).isoformat(),),
        ).fetchall()


def confirmar_lembrete(identificador):
    if not ARQUIVO_AGENDA.exists() and not ARQUIVO_AGENDA.is_symlink():
        return False
    with abrir_banco(ARQUIVO_AGENDA, "agenda", gravar=True) as banco:
        if not tem_lembretes(banco):
            return False
        return banco.execute(
            "UPDATE compromissos SET lembrete = NULL WHERE id = ? AND lembrete <= ?",
            (identificador, datetime.now(UTC).isoformat()),
        ).rowcount > 0


def tem_lembretes(banco):
    return any(item[1] == "lembrete" for item in banco.execute("PRAGMA table_info(compromissos)"))
