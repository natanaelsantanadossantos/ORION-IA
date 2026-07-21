from seguranca import autorizar_acesso_internet


def verificar_portal_internet():
    autorizado = autorizar_acesso_internet("consultar")

    if not autorizado:
        return "O acesso à internet foi bloqueado pela segurança."

    return (
        "O Portal Seguro de Internet está preparado, "
        "mas as pesquisas ainda não foram liberadas."
    )
