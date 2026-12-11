"""Painel privado de desenvolvimento do Orion IA."""

import argparse
import hmac
import secrets
import sqlite3
from pathlib import Path
from datetime import datetime
from html import escape
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from time import monotonic
from urllib.parse import parse_qs

from administrador import autenticar_administrador, versao_credencial
from agenda import (
    FORMATO, adicionar_compromisso, cancelar_compromisso, confirmar_lembrete,
    consultar_lembretes, definir_lembrete, fuso_agenda,
    interpretar_horario, listar_compromissos,
)
from comandos import ler_identificador
from consultas import responder_consulta
from constelacao import estrelas
from internet import estado_leitura
from seguranca import verificar_comando
from memoria import ErroMemoria, carregar_memoria, definir_dado, esquecer_dado
from tarefas import (
    concluir_tarefa, criar_tarefa, definir_prazo, definir_prioridade, editar_tarefa,
    excluir_tarefa, listar_tarefas, validar_titulo,
)


COOKIE_LOGIN = "__Host-orion-login"
COOKIE_SESSAO = "__Host-orion-sessao"
DURACAO_SESSAO = 1800
ARQUIVO_VOZ = Path(__file__).with_name("voz.js")

ESTILO = """
:root{color-scheme:dark;font:100% system-ui,sans-serif;background:#101322;color:#f0f2fb}
*{box-sizing:border-box}body{margin:0}main{width:min(100% - 2rem,58rem);margin:3rem auto}
header{display:flex;align-items:center;justify-content:space-between;gap:1rem;margin-bottom:2rem}
.marca{font-weight:750;letter-spacing:.08em;color:#becbff}h1{font-size:clamp(1.8rem,7vw,3rem)}
h1,h2,p{margin-top:0}h2{font-size:1.2rem;margin-bottom:.8rem}
section,.constelacao{background:#1b2035;border:1px solid #353c59;border-radius:1rem;padding:1.25rem}
.painel{margin-top:1rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(18rem,100%),1fr));gap:1rem}
.login{width:min(100%,26rem);margin-inline:auto}label{display:block;margin-bottom:.5rem}
input,select,button{font:inherit;min-height:2.75rem;border-radius:.6rem;padding:.6rem .9rem}
input,select{width:100%;background:#111629;color:inherit;border:1px solid #808bad;margin-bottom:1rem}
button{background:#b9c8ff;color:#151d3e;border:0;font-weight:700;cursor:pointer}
:focus-visible{outline:3px solid #deb9ff;outline-offset:3px}
p,li,dd{overflow-wrap:anywhere}dl,ul{margin:0}dd{margin:0 0 .65rem}dt{color:#cbd3ed}
ul{padding-left:1.25rem}li+li{margin-top:.85rem}.aviso{color:#ffd0bd}
details{margin-top:.75rem}summary{cursor:pointer;color:#becbff;padding:.45rem 0}
details form,section>form{margin-block:.75rem}form+form{margin-top:.65rem}
input[type=checkbox]{width:auto;min-height:auto;margin:.25rem .45rem .75rem 0}
.secundario{background:transparent;color:#becbff;border:1px solid #65718f}
.constelacao{position:relative;isolation:isolate;overflow:hidden;margin-top:1rem;
  background:radial-gradient(ellipse at 85% 0%,#242d55 0%,#161b31 56%,#13182b 100%)}
.constelacao h2{margin-bottom:1rem}
.mapa-estrelas{position:absolute;inset:0;z-index:-1;opacity:.75;pointer-events:none;
  background:radial-gradient(circle at 72% 7%,#a8b9fa 0 2px,transparent 4px),
    radial-gradient(circle at 93% 10%,#c1cbff 0 2px,transparent 4px),
    radial-gradient(circle at 78% 23%,#c1cbff 0 1px,transparent 3px),
    radial-gradient(circle at 82% 21%,#ffe1a4 0 2px,transparent 5px),
    radial-gradient(circle at 86% 19%,#c1cbff 0 1px,transparent 3px),
    radial-gradient(circle at 74% 36%,#a8b9fa 0 2px,transparent 4px),
    radial-gradient(circle at 94% 32%,#a8b9fa 0 2px,transparent 4px)}
.estado-modulo{display:block;color:#d1daff;font-size:.875rem;margin-top:.2rem}
.modulos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(14rem,100%),1fr));gap:.65rem}
.estrela{margin:0;min-width:0;border:1px solid #526080;border-radius:.75rem;
  background:#171e34;padding:.2rem .85rem .6rem;overflow-wrap:anywhere}
.estrela summary{min-height:2.75rem;color:#f0f2fb;font-weight:700}
.estrela summary::marker{color:var(--cor-estrela,#b9c8ff)}
.estrela p{margin:.5rem 0;color:#d1daee}
.estrela a{display:inline-flex;align-items:center;min-height:2.75rem;color:#c2d0ff}
.estrela-principal{--cor-estrela:#ffe1a4;border-color:#9b7844;
  background:linear-gradient(100deg,#302840,#1b223a);margin-bottom:1rem}
.estrela-principal summary{color:#ffe1a4}
.estrela-indisponivel{--cor-estrela:#a0aac2;border-style:dashed}
.painel section:target{border-color:#b9c8ff}
.feedback{white-space:pre-line;padding:.8rem 1rem;border:1px solid #65718f;border-radius:.6rem}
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


def formulario(token, acao, conteudo, botao, *, identificador=None, secundario=False):
    item = "" if identificador is None else f'<input type="hidden" name="id" value="{identificador}">'
    estilo = ' class="secundario"' if secundario else ""
    return f"""<form action="/alterar" method="post">
<input type="hidden" name="csrf" value="{token}">
<input type="hidden" name="acao" value="{acao}">{item}
{conteudo}<button type="submit"{estilo}>{botao}</button></form>"""


def cartao_estrela(estrela, *, principal=False, terminal=False):
    classe = "estrela"
    if principal:
        classe += " estrela-principal"
    elif estrela.estado in ("Indisponível", "Em planejamento", "Desativado", "Bloqueado"):
        classe += " estrela-indisponivel"
    estado = f"{estrela.estado} · no terminal" if terminal else estrela.estado
    link = ""
    if estrela.destino:
        link = f'<a href="#{estrela.destino}">Abrir {escape(estrela.nome)}</a>'
        if estrela.destino == "conversa":
            link = '<a href="#conversa">Abrir Conversar com Orion</a>'
    return f"""<details class="{classe}"{' open' if principal else ''}>
<summary><span aria-hidden="true">✦</span> {escape(estrela.nome)}
<span class="estado-modulo">{escape(estado)}</span></summary>
<p>{escape(estrela.funcao)}</p>
<p><strong>Controle de acesso</strong> · {escape(estrela.acesso)}</p>{link}
</details>"""


def constelacao_web():
    estado_portal = estado_leitura(admin_autenticado=True)
    principal, *modulos = estrelas(estado_portal, admin_autenticado=True)
    cartoes = "".join(
        cartao_estrela(estrela, terminal=estrela.nome in ("Portal Seguro de Internet", "Pesquisa", "Clima"))
        for estrela in modulos
    )
    return f"""
<section class="constelacao" aria-labelledby="titulo-constelacao">
<div class="mapa-estrelas" aria-hidden="true"></div>
<h2 id="titulo-constelacao">Constelação</h2>
{cartao_estrela(principal, principal=True)}
<div class="modulos">{cartoes}</div>
</section>"""


def painel(token, mensagem="", *, erro=False):
    memoria = carregar_memoria()
    tarefas = listar_tarefas()
    compromissos = listar_compromissos()
    fuso = fuso_agenda()
    lembretes = consultar_lembretes()
    dados = []
    for legenda, chave in (("Nome", "nome"), ("Cidade", "cidade"), ("Trabalho", "trabalho")):
        valor = escape(memoria.get(chave) or "")
        campo = f"""<label>{legenda}<input name="valor" maxlength="200" value="{valor}" required></label>
<input type="hidden" name="campo" value="{chave}">"""
        editar = formulario(token, "salvar_memoria", campo, f"Salvar {legenda.lower()}")
        apagar = ""
        if valor:
            apagar = formulario(
                token, "apagar_memoria",
                f'<input type="hidden" name="campo" value="{chave}">'
                '<label><input type="checkbox" name="confirmar" value="sim" required>Confirmo a remoção</label>',
                f"Remover {legenda.lower()}", secundario=True,
            )
        dados.append(f"<dt>{legenda}</dt><dd>{valor or 'Não informado'}"
                     f"<details><summary>Editar {legenda.lower()}</summary>{editar}{apagar}</details></dd>")

    lista_tarefas = []
    for identificador, titulo, feita, prazo, prioridade in tarefas:
        titulo = escape(titulo)
        estado = "Concluída" if feita else "Pendente"
        metadados = "".join(
            f" · {legenda} {escape(valor)}" for legenda, valor in
            (("Prazo", prazo), ("Prioridade", prioridade)) if valor
        )
        editar = formulario(
            token, "editar_tarefa", f'<label>Título<input name="titulo" value="{titulo}" maxlength="200" required></label>',
            "Salvar tarefa", identificador=identificador,
        )
        opcoes = "".join(
            f'<option value="{chave}"{" selected" if chave == (prioridade or "") else ""}>{rotulo}</option>'
            for chave, rotulo in (("", "Sem prioridade"), ("baixa", "Baixa"), ("media", "Média"), ("alta", "Alta"))
        )
        editar_prazo = formulario(
            token, "prazo_tarefa",
            f'<label>Prazo<input type="date" name="prazo" value="{escape(prazo or "")}"></label>',
            "Salvar prazo", identificador=identificador, secundario=True,
        )
        editar_prioridade = formulario(
            token, "prioridade_tarefa",
            f'<label>Prioridade<select name="prioridade">{opcoes}</select></label>',
            "Salvar prioridade", identificador=identificador, secundario=True,
        )
        concluir = "" if feita else formulario(
            token, "concluir_tarefa", "", "Concluir tarefa", identificador=identificador, secundario=True,
        )
        excluir = formulario(
            token, "excluir_tarefa", '<label><input type="checkbox" name="confirmar" value="sim" required>Confirmo a exclusão</label>',
            "Excluir tarefa", identificador=identificador, secundario=True,
        )
        lista_tarefas.append(
            f"<li>{titulo} · {estado}{metadados}<details><summary>Gerenciar tarefa</summary>"
            f"{editar}{editar_prazo}{editar_prioridade}{concluir}{excluir}</details></li>"
        )
    criar_tarefa_form = formulario(
        token, "criar_tarefa", '<label>Título da tarefa<input name="titulo" maxlength="200" required></label>',
        "Adicionar tarefa",
    )
    agenda = []
    for identificador, titulo, inicio in compromissos:
        data_hora = datetime.fromisoformat(inicio).astimezone(fuso).strftime(FORMATO)
        lembrete = formulario(
            token, "lembrete_agenda", """
<label>Antecedência em minutos<input name="minutos" type="number" min="0" step="1" required></label>
<label><input type="checkbox" name="confirmar" value="sim" required>Confirmo o lembrete</label>""",
            "Salvar lembrete", identificador=identificador,
        )
        cancelar = formulario(
            token, "cancelar_agenda", '<label><input type="checkbox" name="confirmar" value="sim" required>Confirmo o cancelamento</label>',
            "Cancelar compromisso", identificador=identificador, secundario=True,
        )
        agenda.append(
            f"<li>{data_hora} · {escape(titulo)}<details><summary>Gerenciar compromisso</summary>"
            f"{lembrete}{cancelar}</details></li>"
        )
    criar_agenda = formulario(
        token, "criar_agenda", """
<label>Título do compromisso<input name="titulo" maxlength="200" required></label>
<label>Data e hora<input name="inicio" type="datetime-local" required></label>
<label><input type="checkbox" name="confirmar" value="sim" required>Confirmo o horário no fuso da agenda</label>""",
        "Adicionar compromisso",
    )
    lista_lembretes = []
    for identificador, titulo, inicio in lembretes:
        horario = datetime.fromisoformat(inicio).astimezone(fuso).strftime(FORMATO)
        reconhecer = formulario(
            token, "visto_agenda", "", "Marcar como visto",
            identificador=identificador, secundario=True,
        )
        lista_lembretes.append(f"<li>{horario} · {escape(titulo)}{reconhecer}</li>")
    aviso = ""
    if mensagem:
        classe = "feedback aviso" if erro else "feedback"
        papel = "alert" if erro else "status"
        aviso = f'<p id="resposta-orion" class="{classe}" role="{papel}">{escape(mensagem)}</p>'
    consulta = formulario(
        token, "consultar", """
<label>Comando<input id="comando-orion" name="comando" maxlength="200" required
placeholder="Ex.: quais são minhas tarefas"></label>
""", "Consultar",
    )
    return pagina("Painel", f"""
<script src="/voz.js" defer></script>
<header><span class="marca">✦ ORION IA</span><form action="/sair" method="post">
<input type="hidden" name="csrf" value="{token}"><button type="submit">Sair</button></form></header>
<h1>Painel privado</h1>
<section id="conversa"><h2>Conversar com Orion</h2>{consulta}
<div id="controles-voz" hidden>
<button class="secundario" id="ditar-orion" type="button">Ditar comando</button>
<button class="secundario" id="ditar-navegador" type="button" hidden>Ditar pelo navegador</button>
<button class="secundario" id="parar-orion" type="button" hidden>Parar gravação</button>
<button class="secundario" id="ouvir-orion" type="button" hidden>Ouvir resposta</button>
<p id="estado-voz" role="status"></p>
</div>{aviso}</section>
{constelacao_web()}
<div class="painel">
<section id="memoria"><h2>Memória</h2><dl>{"".join(dados)}</dl></section>
<section id="tarefas"><h2>Tarefas</h2><ul>{"".join(lista_tarefas) or "<li>Nenhuma tarefa cadastrada.</li>"}</ul>
<details><summary>Nova tarefa</summary>{criar_tarefa_form}</details></section>
<section id="agenda"><h2>Agenda</h2><p>{escape(fuso.key)}</p><ul>{"".join(agenda) or "<li>Nenhum compromisso cadastrado.</li>"}</ul>
<details><summary>Novo compromisso</summary>{criar_agenda}</details>
<h2>Lembretes pendentes</h2><ul>{"".join(lista_lembretes) or "<li>Nenhum lembrete pendente.</li>"}</ul>
</section>
</div>""")


def aplicar_alteracao(campos):
    acao = campos.get("acao")
    if acao == "consultar":
        comando = campos.get("comando", "")
        permitido, mensagem = verificar_comando(comando)
        if not permitido:
            return mensagem
        consulta = responder_consulta(comando, admin_autenticado=True)
        if consulta is not None:
            return consulta[1]
        return "Você pode perguntar o seu nome, consultar tarefas, agenda ou hora."
    if acao == "salvar_memoria":
        valor = validar_titulo(campos.get("valor", ""))
        if definir_dado(campos.get("campo"), valor):
            return "Memória atualizada."
    elif acao == "apagar_memoria":
        exigir_confirmacao(campos)
        if esquecer_dado(campos.get("campo")):
            return "Dado removido da memória."
    elif acao == "criar_tarefa":
        criar_tarefa(campos.get("titulo", ""))
        return "Tarefa adicionada."
    elif acao in ("editar_tarefa", "concluir_tarefa", "excluir_tarefa"):
        identificador = ler_identificador(campos.get("id", ""))
        if acao == "editar_tarefa":
            sucesso = editar_tarefa(identificador, campos.get("titulo", ""))
        elif acao == "concluir_tarefa":
            sucesso = concluir_tarefa(identificador)
        else:
            exigir_confirmacao(campos)
            sucesso = excluir_tarefa(identificador)
        if sucesso:
            return "Tarefa atualizada."
        raise ValueError("Tarefa não encontrada.")
    elif acao in ("prazo_tarefa", "prioridade_tarefa"):
        identificador = ler_identificador(campos.get("id", ""))
        if acao == "prazo_tarefa":
            sucesso = definir_prazo(identificador, campos.get("prazo") or None)
        else:
            sucesso = definir_prioridade(identificador, campos.get("prioridade") or None)
        if sucesso:
            return "Tarefa atualizada."
        raise ValueError("Tarefa não encontrada.")
    elif acao == "lembrete_agenda":
        exigir_confirmacao(campos)
        minutos = campos.get("minutos", "")
        if not minutos.isascii() or not minutos.isdecimal() or len(minutos) > 10:
            raise ValueError("Informe a antecedência em minutos inteiros.")
        if definir_lembrete(ler_identificador(campos.get("id", "")), int(minutos)):
            return "Lembrete salvo."
        raise ValueError("Compromisso não encontrado.")
    elif acao == "visto_agenda":
        if confirmar_lembrete(ler_identificador(campos.get("id", ""))):
            return "Lembrete marcado como visto."
        raise ValueError("Não há lembrete pendente para esse compromisso.")
    elif acao == "criar_agenda":
        exigir_confirmacao(campos)
        inicio = interpretar_horario(campos.get("inicio", "").replace("T", " "), fuso_agenda())
        adicionar_compromisso(validar_titulo(campos.get("titulo", "")), inicio)
        return "Compromisso adicionado."
    elif acao == "cancelar_agenda":
        exigir_confirmacao(campos)
        if cancelar_compromisso(ler_identificador(campos.get("id", ""))):
            return "Compromisso cancelado."
        raise ValueError("Compromisso não encontrado.")
    else:
        raise ValueError("Ação desconhecida.")
    raise ValueError("Não foi possível alterar a memória.")

def exigir_confirmacao(campos):
    if campos.get("confirmar") != "sim":
        raise ValueError("Confirme a alteração antes de continuar.")


class ServidorOrion(HTTPServer):
    sessao = None
    credencial_da_sessao = None
    csrf_sessao = None
    validade = 0
    bloqueado_ate = 0
    falhas = 0
    mensagem = ""


class PainelOrion(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def responder(self, status, corpo="", *, cookie=None, destino=None, tipo="text/html; charset=utf-8"):
        dados = corpo.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "microphone=(self), camera=(), geolocation=()")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; form-action 'self'; "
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
            and self.server.credencial_da_sessao == versao_credencial()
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
        if self.path == "/voz.js" and self.sessao_ativa():
            self.responder(HTTPStatus.OK, ARQUIVO_VOZ.read_text(encoding="utf-8"),
                           tipo="text/javascript; charset=utf-8")
        elif self.path != "/":
            self.responder(HTTPStatus.NOT_FOUND, "Página indisponível.")
        elif not self.sessao_ativa():
            self.mostrar_login()
        else:
            try:
                mensagem = self.server.mensagem
                self.server.mensagem = ""
                corpo = painel(self.server.csrf_sessao, mensagem)
            except (ErroMemoria, OSError, sqlite3.Error, ValueError):
                corpo = pagina("Painel", '<p role="alert">Não consegui carregar os dados locais.</p>')
            self.responder(HTTPStatus.OK, corpo)

    def do_POST(self):
        if self.path not in ("/entrar", "/sair", "/alterar"):
            self.responder(HTTPStatus.NOT_FOUND, "Página indisponível.")
            return
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 8192:
                raise ValueError
            campos = parse_qs(
                self.rfile.read(tamanho).decode("ascii"), max_num_fields=6, errors="strict", keep_blank_values=True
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
        if self.path != "/entrar" and not self.sessao_ativa():
            self.responder(HTTPStatus.FORBIDDEN, "Sessão expirada.")
            return
        if self.path == "/alterar":
            self.alterar({chave: valores[0] for chave, valores in campos.items()})
            return
        if self.path == "/sair":
            self.server.validade = 0
            self.server.sessao = None
            self.server.csrf_sessao = None
            self.server.mensagem = ""
            self.responder(
                HTTPStatus.SEE_OTHER, destino="/",
                cookie=f"{COOKIE_SESSAO}=; Max-Age=0; Path=/; Secure; HttpOnly; SameSite=Strict",
            )
            return

        self.entrar(campos.get("senha", [""])[0])

    def alterar(self, campos):
        try:
            self.server.mensagem = aplicar_alteracao(campos)
        except (ErroMemoria, OSError, sqlite3.Error, ValueError) as falha:
            mensagem = str(falha) if isinstance(falha, (ErroMemoria, ValueError)) else (
                "Não foi possível gravar os dados locais."
            )
            try:
                corpo = painel(self.server.csrf_sessao, mensagem, erro=True)
            except (ErroMemoria, OSError, sqlite3.Error, ValueError):
                corpo = pagina("Painel", f'<p role="alert">{escape(mensagem)}</p><a href="/">Voltar</a>')
            self.responder(HTTPStatus.BAD_REQUEST, corpo)
            return
        self.responder(HTTPStatus.SEE_OTHER, destino="/")

    def entrar(self, senha):
        servidor = self.server
        credencial_atual = versao_credencial()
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
            servidor.mensagem = ""
            servidor.sessao = secrets.token_urlsafe(32)
            servidor.credencial_da_sessao = credencial_atual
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
