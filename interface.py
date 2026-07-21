MODULOS = {
    "memória": "Memória",
    "segurança": "Segurança",
    "internet": "Internet",
    "comunicação": "Comunicação",
    "identidade": "Identidade",
    "tempo": "Tempo",
    "sistema": "Sistema",
    "aprendizado": "Aprendizado"
}


def ativar_modulo(nome_modulo):
    nome_formatado = MODULOS.get(
        nome_modulo.lower(),
        nome_modulo.title()
    )

    print(f"\n✦ Estrela ativa: {nome_formatado}")