"""Painel privado de desenvolvimento do Orion IA."""

import argparse
import hmac
import secrets
import sqlite3
from datetime import datetime
from html import escape
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from time import monotonic
from urllib.parse import parse_qs

from administrador import autenticar_administrador
from agenda import FORMATO, fuso_agenda, listar_compromissos
from memoria import ErroMemoria, carregar_memoria
from tarefas import listar_tarefas


COOKIE_LOGIN = "__Host-orion-login"
COOKIE_SESSAO = "__Host-orion-sessao"
DURACAO_SESSAO = 1800

ESTILO = """
:root{color-scheme:dark;font:100% system-ui,sans-serif;background:#101322;color:#f0f2fb}
*{box-sizing:border-box}body{margin:0}main{width:min(100% - 2rem,58rem);margin:3rem auto}
header{display:flex;align-items:center;justify-content:space-between;gap:1rem;margin-bottom:2rem}
.marca{font-weight:750;letter-spacing:.08em;color:#becbff}h1{font-size:clamp(1.8rem,7vw,3rem)}
h1,h2,p{margin-top:0}h2{font-size:1.2rem;margin-bottom:.8rem}
section{background:#1b2035;border:1px solid #353c59;border-radius:1rem;padding:1.25rem}
.painel{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(18rem,100%),1fr));gap:1rem}
.login{width:min(100%,26rem);margin-inline:auto}label{display:block;margin-bottom:.5rem}
input,button{font:inherit;min-height:2.75rem;border-radius:.6rem;padding:.6rem .9rem}
input{width:100%;background:#111629;color:inherit;border:1px solid #808bad;margin-bottom:1rem}
button{background:#b9c8ff;color:#151d3e;border:0;font-weight:700;cursor:pointer}
:focus-visible{outline:3px solid #deb9ff;outline-offset:3px}
p,li,dd{overflow-wrap:anywhere}dl,ul{margin:0}dd{margin:0 0 .65rem}dt{color:#cbd3ed}
ul{padding-left:1.25rem}li+li{margin-top:.65rem}.aviso{color:#ffd0bd}
"""


def pagina(titulo, conteudo):
    return f"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} · Orion IA</title><style>{ESTILO}</style><main>{conteudo}</main></html>"""


def pagina_login(token, mensagem=""):
    aviso = f'<p class="aviso" role="alert">{escape(mensagem)}</p>' if mensagem else ""
    return pagina("Entrar", f"""
<section class="login"><p class="marca">✦ ORION IA</p><h1>Acesso privado</h1>{aviso}
<form action="/entrar" method="post">
<input type="hidden" name="csrf" value="{token}">
<label for="senha">Senha de administrador</label>
<input id="senha" name="senha" type="password" autocomplete="current-password" required>
<button type="submit">Entrar</button>
</form></section>""")


def painel(token):
    memoria = carregar_memoria()
    tarefas = listar_tarefas()
    compromissos = listar_compromissos()
    fuso = fuso_agenda()
    dados = "".join(
        f"<dt>{campo}</dt><dd>{escape(memoria.get(chave) or 'Não informado')}</dd>"
        for campo, chave in (("Nome", "nome"), ("Cidade", "cidade"), ("Trabalho", "trabalho"))
    )
    lista_tarefas = "".join(
        f"<li>{escape(titulo)} · {'Concluída' if feita else 'Pendente'}</li>"
        for _, titulo, feita, _, _ in tarefas
    ) or "<li>Nenhuma tarefa cadastrada.</li>"
    lista_agenda = "".join(
        f"<li>{datetime.fromisoformat(inicio).astimezone(fuso).strftime(FORMATO)} · {escape(titulo)}</li>"
        for _, titulo, inicio in compromissos
    ) or "<li>Nenhum compromisso cadastrado.</li>"
    return pagina("Painel", f"""
<header><span class="marca">✦ ORION IA</span><form action="/sair" method="post">
<input type="hidden" name="csrf" value="{token}"><button type="submit">Sair</button></form></header>
<h1>Painel privado</h1><div class="painel">
<section><h2>Memória</h2><dl>{dados}</dl></section>
<section><h2>Tarefas</h2><ul>{lista_tarefas}</ul></section>
<section><h2>Agenda</h2><p>{escape(fuso.key)}</p><ul>{lista_agenda}</ul></section>
</div>""")


class ServidorOrion(HTTPServer):
    sessao = None
    csrf_sessao = None
    validade = 0
    bloqueado_ate = 0
    falhas = 0


class PainelOrion(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def responder(self, status, corpo="", *, cookie=None, destino=None):
        dados = corpo.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; "
            "base-uri 'none'; frame-ancestors 'none'",
        )
        if cookie:
            self.send_header("Set-Cookie", cookie)
        if destino:
            self.send_header("Location", destino)
        self.end_headers()
        self.wfile.write(dados)

    def cookie(self, nome):
        cookies = SimpleCookie()
        try:
            cookies.load(self.headers.get("Cookie", ""))
        except CookieError:
            return ""
        return cookies[nome].value if nome in cookies else ""

    def sessao_ativa(self):
        return (
            monotonic() < self.server.validade
            and hmac.compare_digest(
                self.cookie(COOKIE_SESSAO).encode(), (self.server.sessao or "").encode()
            )
        )

    def mostrar_login(self, status=HTTPStatus.OK, mensagem=""):
        token = secrets.token_urlsafe(32)
        self.responder(
            status, pagina_login(token, mensagem),
            cookie=f"{COOKIE_LOGIN}={token}; Path=/; Secure; HttpOnly; SameSite=Strict",
        )

    def do_GET(self):
        if self.path != "/":
            self.responder(HTTPStatus.NOT_FOUND, "Página indisponível.")
        elif not self.sessao_ativa():
            self.mostrar_login()
        else:
            try:
                corpo = painel(self.server.csrf_sessao)
            except (ErroMemoria, OSError, sqlite3.Error, ValueError):
                corpo = pagina("Painel", '<p role="alert">Não consegui carregar os dados locais.</p>')
            self.responder(HTTPStatus.OK, corpo)

    def do_POST(self):
        if self.path not in ("/entrar", "/sair"):
            self.responder(HTTPStatus.NOT_FOUND, "Página indisponível.")
            return
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 8192:
                raise ValueError
            campos = parse_qs(
                self.rfile.read(tamanho).decode("ascii"), max_num_fields=2, errors="strict"
            )
        except (ValueError, OSError):
            self.responder(HTTPStatus.BAD_REQUEST, "Formulário inválido.")
            return

        csrf = campos.get("csrf", [""])[0]
        esperado = (
            self.cookie(COOKIE_LOGIN) if self.path == "/entrar" else self.server.csrf_sessao
        )
        if not esperado or not hmac.compare_digest(csrf.encode(), esperado.encode()):
            self.responder(HTTPStatus.FORBIDDEN, "Formulário expirado. Volte ao painel.")
            return
        if self.path == "/sair":
            if not self.sessao_ativa():
                self.responder(HTTPStatus.FORBIDDEN, "Sessão expirada.")
                return
            self.server.validade = 0
            self.server.sessao = None
            self.server.csrf_sessao = None
            self.responder(
                HTTPStatus.SEE_OTHER, destino="/",
                cookie=f"{COOKIE_SESSAO}=; Max-Age=0; Path=/; Secure; HttpOnly; SameSite=Strict",
            )
            return

        self.entrar(campos.get("senha", [""])[0])

    def entrar(self, senha):
        servidor = self.server
        if monotonic() < servidor.bloqueado_ate:
            self.mostrar_login(HTTPStatus.TOO_MANY_REQUESTS, "Aguarde um minuto e tente novamente.")
        elif not autenticar_administrador(senha):
            servidor.falhas += 1
            if servidor.falhas >= 5:
                servidor.bloqueado_ate = monotonic() + 60
                servidor.falhas = 0
            self.mostrar_login(HTTPStatus.UNAUTHORIZED, "Acesso negado.")
        else:
            servidor.falhas = 0
            servidor.sessao = secrets.token_urlsafe(32)
            servidor.csrf_sessao = secrets.token_urlsafe(32)
            servidor.validade = monotonic() + DURACAO_SESSAO
            self.responder(
                HTTPStatus.SEE_OTHER, destino="/",
                cookie=f"{COOKIE_SESSAO}={servidor.sessao}; Path=/; Secure; HttpOnly; SameSite=Strict",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Painel privado do Orion IA")
    parser.add_argument("--porta", type=int, default=3000)
    argumentos = parser.parse_args()
    with ServidorOrion(("127.0.0.1", argumentos.porta), PainelOrion) as servidor:
        print(f"Painel Orion disponível em http://localhost:{servidor.server_port}", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
