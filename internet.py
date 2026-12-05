"""Consulta HTTPS de leitura a fontes autorizadas."""

import ipaddress
import json
import os
import socket
import ssl
from html.parser import HTMLParser
from http.client import HTTPSConnection, HTTPException
from time import monotonic
from urllib.parse import quote, urlencode, urljoin, urlsplit, urlunsplit

from seguranca import autorizar_capacidade


DOMINIOS_LEITURA = frozenset({"docs.python.org"})
LIMITE_BYTES = 512 * 1024
TEMPO_LIMITE = 5
MAX_REDIRECIONAMENTOS = 3
REDIRECIONAMENTOS = {301, 302, 303, 307, 308}


class ErroPortal(Exception):
    pass


class TextoPagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titulo = []
        self.paragrafos = []
        self.data = ""
        self.campo = None
        self.ignorado = None

    def handle_starttag(self, tag, attrs):
        if self.ignorado:
            return
        if tag in ("script", "style", "template"):
            self.ignorado = tag
        elif tag in ("title", "p"):
            self.campo = tag
        elif tag == "meta":
            dados = dict(attrs)
            if dados.get("property") == "article:published_time":
                self.data = dados.get("content") or ""

    def handle_endtag(self, tag):
        if self.ignorado:
            if self.ignorado == tag:
                self.ignorado = None
            return
        if tag == self.campo:
            if tag == "p":
                self.paragrafos.append(" ")
            self.campo = None

    def handle_data(self, data):
        if not self.ignorado:
            if self.campo == "title":
                self.titulo.append(data)
            elif self.campo == "p":
                self.paragrafos.append(data)


class ConexaoValidada(HTTPSConnection):
    def __init__(self, dominio, endereco):
        super().__init__(dominio, timeout=TEMPO_LIMITE)
        self.endereco = endereco

    def connect(self):
        # Usa o IP já validado e verifica o certificado para o domínio original.
        with socket.create_connection((self.endereco, 443), self.timeout) as conexao:
            self.sock = self._context.wrap_socket(conexao, server_hostname=self.host)


def validar_url(url, dominios=DOMINIOS_LEITURA):
    partes = urlsplit(url)
    if (
        any(ord(c) < 32 or ord(c) == 127 for c in url)
        or partes.scheme != "https"
        or partes.hostname not in dominios
        or partes.username is not None
        or partes.password is not None
        or partes.port not in (None, 443)
    ):
        raise ErroPortal("Use uma URL HTTPS de um domínio autorizado.")
    return partes


def resolver_endereco(dominio):
    enderecos = socket.getaddrinfo(dominio, 443, type=socket.SOCK_STREAM)
    ips = [ipaddress.ip_address(item[4][0]) for item in enderecos]
    if not ips or any(not ip.is_global or ip.is_multicast for ip in ips):
        raise ErroPortal("O destino da consulta foi bloqueado.")
    return str(ips[0])


def ler_resposta(resposta, tipos):
    tipo = resposta.headers.get_content_type()
    if tipo not in tipos:
        raise ErroPortal("A fonte retornou um tipo de conteúdo inesperado.")
    if resposta.headers.get("Content-Encoding", "identity").lower() != "identity":
        raise ErroPortal("A codificação da resposta não é suportada.")
    if int(resposta.headers.get("Content-Length", "0")) > LIMITE_BYTES:
        raise ErroPortal("A página excede o limite de tamanho.")

    conteudo = bytearray()
    prazo = monotonic() + TEMPO_LIMITE
    while len(conteudo) <= LIMITE_BYTES:
        if monotonic() >= prazo:
            raise TimeoutError
        bloco = resposta.read1(min(65536, LIMITE_BYTES + 1 - len(conteudo)))
        if not bloco:
            return tipo, conteudo.decode(
                resposta.headers.get_content_charset() or "utf-8", errors="replace"
            )
        conteudo.extend(bloco)

    raise ErroPortal("A página excede o limite de tamanho.")


def obter_pagina(url, *, dominios=DOMINIOS_LEITURA, tipos=("text/html", "text/plain")):
    for _ in range(MAX_REDIRECIONAMENTOS + 1):
        partes = validar_url(url, dominios)
        endereco = resolver_endereco(partes.hostname)
        caminho = urlunsplit(("", "", quote(partes.path or "/", safe="/%:@!$&'()*+,;=-._~"),
                              quote(partes.query, safe="%/?&=:+,;@!$'()*-._~"), ""))
        conexao = ConexaoValidada(partes.hostname, endereco)
        try:
            conexao.request(
                "GET", caminho,
                headers={"Accept": ", ".join(tipos), "User-Agent": "OrionIA/0.7 (personal assistant)"},
            )
            with conexao.getresponse() as resposta:
                if resposta.status in REDIRECIONAMENTOS:
                    destino = resposta.headers.get("Location")
                    if not destino:
                        raise ErroPortal("A fonte retornou um redirecionamento inválido.")
                    url = urljoin(url, destino)
                    continue
                if resposta.status != 200:
                    raise ErroPortal(f"A fonte retornou HTTP {resposta.status}.")
                tipo, conteudo = ler_resposta(resposta, tipos)
                return urlunsplit(partes._replace(fragment="")), tipo, conteudo
        finally:
            conexao.close()
    raise ErroPortal("A fonte excedeu o limite de redirecionamentos.")


def consultar_json(dominio, caminho, parametros):
    url = f"https://{dominio}{caminho}?{urlencode(parametros)}"
    _, _, corpo = obter_pagina(
        url, dominios=frozenset({dominio}), tipos=("application/json",)
    )
    return json.loads(corpo)


def leitura_habilitada():
    return os.environ.get("ORION_PORTAL_LEITURA") == "1"


def texto_seguro(texto, limite):
    return " ".join("".join(c if c.isprintable() else " " for c in texto).split())[:limite]


def estado_leitura(*, admin_autenticado=False):
    if not leitura_habilitada():
        return "Desativado"
    if not admin_autenticado or not autorizar_capacidade("portal", "ler_pagina"):
        return "Bloqueado"
    return "Disponível"


def motivo_falha_rede(erro):
    if isinstance(erro, ssl.SSLCertVerificationError):
        return "A verificação do certificado HTTPS falhou."
    if isinstance(erro, socket.gaierror):
        return "O ambiente não conseguiu resolver o endereço da fonte (DNS)."
    if isinstance(erro, TimeoutError):
        return "A fonte não respondeu dentro do tempo limite."
    if isinstance(erro, ConnectionRefusedError):
        return "A conexão HTTPS foi recusada."
    if isinstance(erro, OSError):
        return "Não foi possível estabelecer uma conexão HTTPS no ambiente atual."
    return "A fonte retornou uma resposta inesperada."


def consultar_pagina(url, *, admin_autenticado=False):
    if estado_leitura(admin_autenticado=admin_autenticado) != "Disponível":
        return "Leitura desativada. É necessário habilitar o Portal Seguro e entrar como administrador."

    try:
        destino, tipo, conteudo = obter_pagina(url)
        pagina = TextoPagina()
        if tipo == "text/html":
            pagina.feed(conteudo)
            pagina.close()
            conteudo = "".join(pagina.paragrafos)
        titulo = texto_seguro("".join(pagina.titulo), 180) or "Título indisponível"
        trecho = texto_seguro(conteudo, 500)
        if not trecho:
            return f"Sem trecho de texto disponível. Fonte: {texto_seguro(destino, 2048)}"
        data = texto_seguro(pagina.data, 40) or "indisponível"
        return f"{titulo}\nFonte: {texto_seguro(destino, 2048)}\nData: {data}\nTrecho da fonte: {trecho}"
    except ErroPortal as erro:
        return str(erro)
    except (OSError, HTTPException, LookupError, ValueError) as erro:
        return f"Não foi possível ler a fonte. {motivo_falha_rede(erro)}"


def verificar_portal_internet():
    if not autorizar_capacidade("portal", "consultar_estado"):
        return "O acesso à internet foi bloqueado pela segurança."
    if leitura_habilitada():
        return "Portal Seguro de Internet: use ler página <URL> em uma sessão administrativa."
    return "O Portal Seguro de Internet está preparado, mas as pesquisas ainda não foram liberadas."
