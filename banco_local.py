import os
import sqlite3
from contextlib import closing, contextmanager

from seguranca import autorizar_capacidade


@contextmanager
def abrir_banco(caminho, modulo, *, gravar=False):
    acao = "gravar" if gravar else "ler"
    if not autorizar_capacidade(modulo, acao) or caminho.is_symlink():
        raise PermissionError("Acesso ao banco local bloqueado.")
    if gravar:
        descritor = os.open(caminho, os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        os.close(descritor)
    modo = "rw" if gravar else "ro"
    with closing(sqlite3.connect(f"{caminho.as_uri()}?mode={modo}", uri=True)) as banco:
        with banco:
            banco.execute("BEGIN IMMEDIATE" if gravar else "BEGIN")
            yield banco
