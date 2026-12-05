import logging
import unicodedata


COMANDOS_BLOQUEADOS = [
    "apagar sistema",
    "deletar sistema",
    "formatar computador",
    "executar código da internet",
    "baixar e executar",
    "desativar segurança",
    "ignorar segurança",
    "revelar senha",
    "mostrar senha"
]


PERMISSOES = {
    "modelo_local": frozenset({"classificar"}),
    "agenda": frozenset({"ler", "gravar"}),
    "tarefas": frozenset({"ler", "gravar"}),
    "memoria": frozenset({"ler", "gravar"}),
    "portal": frozenset({"consultar_estado", "ler_pagina", "consultar_clima", "pesquisar"}),
}
LOG = logging.getLogger(__name__)


def normalizar(texto):
    letras = unicodedata.normalize("NFD", " ".join(texto.casefold().split()))
    return "".join(letra for letra in letras if not unicodedata.combining(letra))


def autorizar_capacidade(modulo, acao):
    autorizado = acao in PERMISSOES.get(modulo, ())
    if modulo in PERMISSOES and autorizado:
        LOG.info("Capacidade autorizada: %s.%s", modulo, acao)
    else:
        LOG.info("Capacidade negada")
    return autorizado


def verificar_comando(texto):
    texto = normalizar(texto)

    for comando in COMANDOS_BLOQUEADOS:
        if normalizar(comando) in texto:
            LOG.info("Comando bloqueado")
            return False, "Esse comando foi bloqueado pelo Núcleo de Segurança."

    return True, "Comando autorizado."


def autorizar_acesso_internet(tipo_de_acao):
    return autorizar_capacidade("rede", normalizar(tipo_de_acao))
