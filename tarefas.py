"""Persistência local das tarefas pessoais do ORION."""

from contextlib import contextmanager
from datetime import date
from pathlib import Path

from banco_local import abrir_banco


ARQUIVO_TAREFAS = Path(__file__).resolve().with_name("tarefas.local.sqlite3")


@contextmanager
def abrir_tarefas(*, gravar=False):
    with abrir_banco(ARQUIVO_TAREFAS, "tarefas", gravar=gravar) as banco:
        if gravar:
            banco.execute("""
                CREATE TABLE IF NOT EXISTS tarefas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titulo TEXT NOT NULL,
                    concluida INTEGER NOT NULL DEFAULT 0 CHECK (concluida IN (0, 1))
                )
            """)
            colunas = colunas_tarefas(banco)
            if "prazo" not in colunas:
                banco.execute("ALTER TABLE tarefas ADD COLUMN prazo TEXT")
            if "prioridade" not in colunas:
                banco.execute(
                    "ALTER TABLE tarefas ADD COLUMN prioridade TEXT "
                    "CHECK (prioridade IN ('baixa', 'media', 'alta'))"
                )
        yield banco


def colunas_tarefas(banco):
    return {coluna[1] for coluna in banco.execute("PRAGMA table_info(tarefas)")}


def listar_tarefas():
    if not ARQUIVO_TAREFAS.exists() and not ARQUIVO_TAREFAS.is_symlink():
        return []
    with abrir_tarefas() as banco:
        colunas = colunas_tarefas(banco)
        if not colunas:
            return []
        prazo = "prazo" if "prazo" in colunas else "NULL"
        prioridade = "prioridade" if "prioridade" in colunas else "NULL"
        return banco.execute(
            f"SELECT id, titulo, concluida, {prazo}, {prioridade} "
            "FROM tarefas ORDER BY concluida, id"
        ).fetchall()


def validar_titulo(titulo):
    titulo = titulo.strip()
    if not titulo or len(titulo) > 200 or not titulo.isprintable():
        raise ValueError("Use um título de 1 a 200 caracteres imprimíveis.")
    return titulo


def criar_tarefa(titulo):
    titulo = validar_titulo(titulo)
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute("INSERT INTO tarefas (titulo) VALUES (?)", (titulo,)).lastrowid


def editar_tarefa(identificador, titulo):
    titulo = validar_titulo(titulo)
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute(
            "UPDATE tarefas SET titulo = ? WHERE id = ?", (titulo, identificador)
        ).rowcount > 0


def concluir_tarefa(identificador):
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute(
            "UPDATE tarefas SET concluida = 1 WHERE id = ?", (identificador,)
        ).rowcount > 0


def excluir_tarefa(identificador):
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute("DELETE FROM tarefas WHERE id = ?", (identificador,)).rowcount > 0



def definir_prazo(identificador, prazo):
    if prazo is not None:
        try:
            prazo_data = date.fromisoformat(prazo)
        except ValueError:
            raise ValueError("Use uma data válida no formato AAAA-MM-DD.") from None
        if prazo_data.isoformat() != prazo:
            raise ValueError("Use uma data válida no formato AAAA-MM-DD.")
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute(
            "UPDATE tarefas SET prazo = ? WHERE id = ?", (prazo, identificador)
        ).rowcount > 0


def definir_prioridade(identificador, prioridade):
    if prioridade not in (None, "baixa", "media", "alta"):
        raise ValueError("Use prioridade baixa, média, alta ou limpar.")
    with abrir_tarefas(gravar=True) as banco:
        return banco.execute(
            "UPDATE tarefas SET prioridade = ? WHERE id = ?", (prioridade, identificador)
        ).rowcount > 0
