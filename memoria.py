import json
import os
import sqlite3
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from banco_local import abrir_banco
from seguranca import autorizar_capacidade


ARQUIVO_MEMORIA = Path(__file__).resolve().with_name("memoria.json")
CAMPOS = ("nome", "cidade", "trabalho")
VERSAO_ESQUEMA = 1


class ErroMemoria(Exception):
    """O arquivo de memória precisa de atenção antes de novas alterações."""


def arquivo_banco():
    return ARQUIVO_MEMORIA.with_suffix(".local.sqlite3")


def usar_banco():
    caminho = arquivo_banco()
    return caminho.exists() or caminho.is_symlink()


def carregar_memoria():
    if usar_banco():
        try:
            with abrir_banco(arquivo_banco(), "memoria") as banco:
                dados = {chave: json.loads(valor) for chave, valor in banco.execute(
                    "SELECT chave, valor FROM memoria"
                )}
        except (OSError, sqlite3.Error, ValueError) as erro:
            raise ErroMemoria("Não consegui ler o banco da memória.") from erro
        return validar_memoria(dados)
    return carregar_memoria_json()


def carregar_memoria_json():
    if not autorizar_capacidade("memoria", "ler") or ARQUIVO_MEMORIA.is_symlink():
        raise ErroMemoria("A leitura da memória foi bloqueada pelo Núcleo de Segurança.")
    try:
        memoria = json.loads(ARQUIVO_MEMORIA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"versao": VERSAO_ESQUEMA}
    except (ValueError, OSError) as erro:
        raise ErroMemoria("Não consegui ler a memória. Verifique o arquivo local.") from erro

    return validar_memoria(memoria)


def validar_memoria(memoria):
    if (
        not isinstance(memoria, dict)
        or type(memoria.get("versao", VERSAO_ESQUEMA)) is not int
        or memoria.get("versao", VERSAO_ESQUEMA) != VERSAO_ESQUEMA
        or any(not isinstance(memoria.get(campo, ""), str) for campo in CAMPOS)
    ):
        raise ErroMemoria("O formato da memória é incompatível. Verifique o arquivo local.")

    return {**memoria, "versao": VERSAO_ESQUEMA}


def salvar_memoria(memoria):
    if usar_banco():
        try:
            dados = validar_memoria(memoria)
            with abrir_banco(arquivo_banco(), "memoria", gravar=True) as banco:
                banco.execute("DELETE FROM memoria")
                gravar_registros(banco, dados)
            return True
        except (OSError, sqlite3.Error, ErroMemoria):
            return False
    if not autorizar_capacidade("memoria", "gravar") or ARQUIVO_MEMORIA.is_symlink():
        return False
    temporario = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=ARQUIVO_MEMORIA.parent, delete=False
        ) as arquivo:
            temporario = Path(arquivo.name)
            json.dump(memoria, arquivo, ensure_ascii=False, indent=4)
            arquivo.write("\n")
            arquivo.flush()
            os.fsync(arquivo.fileno())
        temporario.replace(ARQUIVO_MEMORIA)
        return True
    except OSError:
        return False
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)


def definir_dado(campo, valor):
    valor = valor.strip()
    if campo not in CAMPOS or not valor:
        return False
    if usar_banco():
        return alterar_registro(campo, valor)
    memoria = carregar_memoria()
    memoria[campo] = valor
    return salvar_memoria(memoria)


def esquecer_dado(campo):
    if campo not in CAMPOS:
        return False
    if usar_banco():
        return alterar_registro(campo, None)
    memoria = carregar_memoria()
    if campo not in memoria:
        return True
    del memoria[campo]
    return salvar_memoria(memoria)


def definir_nome(nome):
    return definir_dado("nome", nome.title())


def obter_nome():
    return carregar_memoria().get("nome", "")



def gravar_registros(banco, dados):
    banco.executemany(
        "INSERT INTO memoria (chave, valor) VALUES (?, ?) "
        "ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor",
        ((chave, json.dumps(valor, ensure_ascii=False)) for chave, valor in dados.items()),
    )


def alterar_registro(campo, valor):
    try:
        with abrir_banco(arquivo_banco(), "memoria", gravar=True) as banco:
            if valor is None:
                banco.execute("DELETE FROM memoria WHERE chave = ?", (campo,))
            else:
                gravar_registros(banco, {campo: valor})
        return True
    except (OSError, sqlite3.Error):
        return False


def migrar_memoria():
    if usar_banco():
        carregar_memoria()
        return False
    # Leia e valide a origem antes de criar um banco vazio.
    dados = carregar_memoria_json()
    destino = arquivo_banco()
    try:
        with TemporaryDirectory(dir=destino.parent) as pasta:
            temporario = Path(pasta) / destino.name
            with abrir_banco(temporario, "memoria", gravar=True) as banco:
                banco.execute("CREATE TABLE memoria (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
                gravar_registros(banco, dados)
            os.link(temporario, destino)
    except FileExistsError:
        carregar_memoria()
        return False
    except (OSError, sqlite3.Error) as erro:
        raise ErroMemoria("Não consegui migrar a memória. O JSON original foi preservado.") from erro
    return True
