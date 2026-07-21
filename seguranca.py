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


def verificar_comando(texto):
    texto = texto.lower().strip()

    for comando in COMANDOS_BLOQUEADOS:
        if comando in texto:
            return (
                False,
                "Esse comando foi bloqueado pelo Núcleo de Segurança."
            )

    return True, "Comando autorizado."


def autorizar_acesso_internet(tipo_de_acao):
    acoes_permitidas = ["consultar", "ler", "pesquisar"]
    return tipo_de_acao.lower() in acoes_permitidas