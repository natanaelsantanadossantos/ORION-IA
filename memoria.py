import json
from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent
ARQUIVO_MEMORIA = PASTA_PROJETO / "memoria.json"


def salvar_memoria(memoria):
    try:
        with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as arquivo:
            json.dump(memoria, arquivo, ensure_ascii=False, indent=4)

        return True

    except OSError:
        return False


def criar_memoria_inicial():
    memoria = {"nome": ""}
    salvar_memoria(memoria)
    return memoria


def carregar_memoria():
    if not ARQUIVO_MEMORIA.exists():
        return criar_memoria_inicial()

    try:
        with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)

    except (json.JSONDecodeError, OSError):
        return criar_memoria_inicial()


def definir_nome(nome):
    nome = nome.strip().title()

    if not nome:
        return False

    memoria = carregar_memoria()
    memoria["nome"] = nome
    return salvar_memoria(memoria)


def obter_nome():
    memoria = carregar_memoria()
    return memoria.get("nome", "")