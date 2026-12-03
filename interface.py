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
    print("✦ Núcleo de Segurança — Ativo, estrela principal")
    print(f"· Portal Seguro de Internet — {estado_portal}")
    estado_admin = "Sessão ativa" if admin_autenticado else "Bloqueado até o login"
    print(f"· Administração — {estado_admin}")
    for chave in ("memória", "comunicação", "identidade", "tempo", "tarefas", "agenda", "sistema"):
        print(f"· {MODULOS[chave]} — Disponível")
    print(f"· {MODULOS['aprendizado']} — Indisponível (em desenvolvimento)")
