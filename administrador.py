"""Cadastro e autenticação do proprietário no terminal privado do ORION."""

import getpass
import hashlib
import hmac
import json
import os
import secrets
import warnings
from pathlib import Path
from tempfile import NamedTemporaryFile


ARQUIVO_ADMIN = Path(__file__).resolve().with_name("administrador.local.json")
VERSAO_CREDENCIAL = 1
TAMANHO_SAL = 16
TAMANHO_CHAVE = 32


def ler_senha(mensagem):
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(mensagem)


def derivar_chave(senha, sal):
    return hashlib.scrypt(
        senha.encode("utf-8"), salt=sal, n=2**17, r=8, p=1,
        maxmem=256 * 1024 * 1024, dklen=TAMANHO_CHAVE,
    )


def cadastrar_administrador(senha):
    if len(senha) < 15:
        raise ValueError("Use uma senha com pelo menos 15 caracteres.")

    sal = secrets.token_bytes(TAMANHO_SAL)
    credencial = {
        "versao": VERSAO_CREDENCIAL,
        "sal": sal.hex(),
        "chave": derivar_chave(senha, sal).hex(),
    }
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=ARQUIVO_ADMIN.parent,
    ) as arquivo:
        json.dump(credencial, arquivo)
        arquivo.flush()
        os.fsync(arquivo.fileno())
        # O vínculo é criado de forma exclusiva, mesmo em cadastros simultâneos.
        os.link(arquivo.name, ARQUIVO_ADMIN)


def autenticar_administrador(senha):
    try:
        if ARQUIVO_ADMIN.is_symlink():
            return False
        dados = json.loads(ARQUIVO_ADMIN.read_text(encoding="utf-8"))
        if not isinstance(dados, dict) or dados.get("versao") != VERSAO_CREDENCIAL:
            return False
        sal = bytes.fromhex(dados["sal"])
        chave = bytes.fromhex(dados["chave"])
        if len(sal) != TAMANHO_SAL or len(chave) != TAMANHO_CHAVE:
            return False
        return hmac.compare_digest(derivar_chave(senha, sal), chave)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def cadastrar_no_terminal():
    try:
        if os.path.lexists(ARQUIVO_ADMIN):
            raise FileExistsError
        senha = ler_senha("Crie a senha de administrador: ")
        if senha != ler_senha("Repita a senha: "):
            print("ORION: As senhas são diferentes. Cadastro cancelado.")
            return 1
        cadastrar_administrador(senha)
    except FileExistsError:
        print("ORION: O administrador já está cadastrado.")
        return 1
    except ValueError as erro:
        print(f"ORION: {erro}")
        return 1
    except (EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        print("\nORION: Cadastro cancelado. Use um terminal privado com entrada oculta.")
        return 1
    except OSError:
        print("ORION: Não consegui gravar a credencial local.")
        return 1

    print("ORION: Administrador cadastrado.")
    return 0
