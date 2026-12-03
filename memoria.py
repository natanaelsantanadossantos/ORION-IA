import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from seguranca import autorizar_capacidade


ARQUIVO_MEMORIA = Path(__file__).resolve().with_name("memoria.json")
CAMPOS = ("nome", "cidade", "trabalho")
VERSAO_ESQUEMA = 1


class ErroMemoria(Exception):
    """O arquivo de memória precisa de atenção antes de novas alterações."""


def carregar_memoria():
    if not autorizar_capacidade("memoria", "ler") or ARQUIVO_MEMORIA.is_symlink():
        raise ErroMemoria("A leitura da memória foi bloqueada pelo Núcleo de Segurança.")
    try:
        memoria = json.loads(ARQUIVO_MEMORIA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"versao": VERSAO_ESQUEMA}
    except (ValueError, OSError) as erro:
        raise ErroMemoria("Não consegui ler a memória. Verifique o arquivo local.") from erro

    if (
        not isinstance(memoria, dict)
        or type(memoria.get("versao", VERSAO_ESQUEMA)) is not int
        or memoria.get("versao", VERSAO_ESQUEMA) != VERSAO_ESQUEMA
        or any(not isinstance(memoria.get(campo, ""), str) for campo in CAMPOS)
    ):
        raise ErroMemoria("O formato da memória é incompatível. Verifique o arquivo local.")

    return {**memoria, "versao": VERSAO_ESQUEMA}


def salvar_memoria(memoria):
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
    memoria = carregar_memoria()
    memoria[campo] = valor
    return salvar_memoria(memoria)


def esquecer_dado(campo):
    if campo not in CAMPOS:
        return False
    memoria = carregar_memoria()
    if campo not in memoria:
        return True
    del memoria[campo]
    return salvar_memoria(memoria)


def definir_nome(nome):
    return definir_dado("nome", nome.title())


def obter_nome():
    return carregar_memoria().get("nome", "")
