from constelacao import estrelas


MODULOS = {
    "memória": "Memória",
    "segurança": "Segurança",
    "internet": "Internet",
    "comunicação": "Comunicação",
    "identidade": "Identidade",
    "tempo": "Tempo",
    "tarefas": "Tarefas",
    "agenda": "Agenda",
    "clima": "Clima",
    "sistema": "Sistema",
    "aprendizado": "Aprendizado"
}


def ativar_modulo(nome_modulo):
    nome_formatado = MODULOS.get(
        nome_modulo.lower(),
        nome_modulo.title()
    )

    print(f"\n✦ Estrela ativa: {nome_formatado}")


def mostrar_constelacao(estado_portal, admin_autenticado):
    print("\nORION: Constelação")
    for indice, estrela in enumerate(estrelas(estado_portal, admin_autenticado)):
        simbolo = "✦" if indice == 0 else "·"
        print(f"{simbolo} {estrela.nome} — {estrela.estado}")
        print(f"  {estrela.funcao} {estrela.acesso}")
