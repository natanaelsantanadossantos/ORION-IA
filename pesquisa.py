"""Pesquisa enciclopédica de leitura pela Wikipédia em português."""

from html.parser import HTMLParser
from http.client import HTTPException

from internet import ErroPortal, consultar_json, leitura_habilitada, motivo_falha_rede, texto_seguro
from seguranca import autorizar_capacidade


DOMINIO = "pt.wikipedia.org"
LIMITE_RESULTADOS = 3


class ExtratoTexto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.partes = []

    def handle_data(self, data):
        self.partes.append(data)


def formatar_resultado(item):
    if not isinstance(item, dict):
        return None
    identificador = item.get("pageid")
    titulo = item.get("title")
    if type(identificador) is not int or identificador < 1 or not isinstance(titulo, str):
        return None
    titulo = texto_seguro(titulo, 180)
    if not titulo:
        return None
    extrato = ExtratoTexto()
    trecho = item.get("snippet")
    if isinstance(trecho, str):
        extrato.feed(trecho)
        extrato.close()
    texto = texto_seguro("".join(extrato.partes), 300)
    fonte = f"https://{DOMINIO}/?curid={identificador}"
    return f"{titulo}\n{texto or 'Trecho indisponível.'}\nFonte: {fonte}"


def pesquisar(tema, *, admin_autenticado=False):
    tema = tema.strip()
    if not tema or len(tema) > 200 or not tema.isprintable():
        return "Use pesquisar seguido de um tema de 1 a 200 caracteres."
    if (
        not admin_autenticado
        or not leitura_habilitada()
        or not autorizar_capacidade("portal", "pesquisar")
    ):
        return "Pesquisa desativada. Habilite o Portal Seguro e entre como administrador."

    try:
        dados = consultar_json(
            DOMINIO, "/w/api.php",
            {
                "action": "query", "list": "search", "srsearch": tema,
                "srlimit": LIMITE_RESULTADOS, "srnamespace": 0,
                "srprop": "snippet", "format": "json",
            },
        )
        itens = dados["query"]["search"]
        if not isinstance(itens, list):
            raise ValueError("Resposta inesperada")
        resultados = [formatar_resultado(item) for item in itens[:LIMITE_RESULTADOS]]
        resultados = [resultado for resultado in resultados if resultado]
        if not resultados:
            return "A Wikipédia em português não retornou resultados utilizáveis."
        return "Resultados da Wikipédia em português\n\n" + "\n\n".join(resultados)
    except ErroPortal as erro:
        return f"Consulta interrompida pelo Portal Seguro. {erro}"
    except (HTTPException, OSError, KeyError, LookupError, TypeError, ValueError) as erro:
        return f"Não foi possível consultar a Wikipédia em português agora. {motivo_falha_rede(erro)}"
