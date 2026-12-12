import io
import re
import unittest
from http.client import HTTPResponse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock, patch
from urllib.parse import urlencode

from orion_web import PainelOrion


class WebTest(unittest.TestCase):
    def setUp(self):
        self.servidor = SimpleNamespace(
            validade=0, sessao=None, credencial_da_sessao=None, csrf_sessao=None, mensagem="", bloqueado_ate=0, falhas=0,
        )

    def pedir(self, metodo, rota, *, cookie="", campos=None):
        corpo = urlencode(campos or {}).encode("ascii")
        entrada = (
            f"{metodo} {rota} HTTP/1.0\r\nCookie: {cookie}\r\n"
            f"Content-Length: {len(corpo)}\r\n\r\n".encode("ascii") + corpo
        )
        requisicao = Mock()
        requisicao.makefile.return_value = io.BytesIO(entrada)
        with patch.object(PainelOrion, "log_message"):
            PainelOrion(requisicao, ("127.0.0.1", 12345), self.servidor)
        saida = b"".join(chamada.args[0] for chamada in requisicao.sendall.call_args_list)
        resposta = HTTPResponse(SimpleNamespace(makefile=lambda *_: io.BytesIO(saida)))
        resposta.begin()
        return resposta.status, resposta.headers, resposta.read().decode()

    def test_dados_privados_login_e_logout(self):
        with (
            patch("orion_web.autenticar_administrador", return_value=True) as autenticar,
            patch("orion_web.carregar_memoria", return_value={"nome": "<b>Pessoa Teste</b>"}) as memoria,
            patch("orion_web.listar_tarefas", return_value=[]),
            patch("orion_web.listar_compromissos", return_value=[]),
            patch("orion_web.consultar_lembretes", return_value=[]),
        ):
            status, cabecalhos, corpo = self.pedir("GET", "/")
            self.assertEqual(status, 200)
            self.assertIn("Acesso privado", corpo)
            self.assertEqual(cabecalhos["Cache-Control"], "no-store")
            memoria.assert_not_called()
            login = cabecalhos["Set-Cookie"].split(";", 1)[0]
            token = re.search(r'name="csrf" value="([^"]+)"', corpo)[1]
            status, _, _ = self.pedir("POST", "/entrar", cookie=login,
                                      campos={"csrf": "incorreto", "senha": "fictícia"})
            self.assertEqual(status, 403)
            autenticar.assert_not_called()
            status, cabecalhos, _ = self.pedir("POST", "/entrar", cookie=login,
                                              campos={"csrf": token, "senha": "fictícia"})
            self.assertEqual(status, 303)
            self.assertIn("Secure; HttpOnly; SameSite=Strict", cabecalhos["Set-Cookie"])
            sessao = cabecalhos["Set-Cookie"].split(";", 1)[0]
            _, _, corpo = self.pedir("GET", "/", cookie=sessao)
            self.assertIn("&lt;b&gt;Pessoa Teste&lt;/b&gt;", corpo)
            self.assertNotIn(sessao.split("=", 1)[1], corpo)
            token_saida = re.search(r'name="csrf" value="([^"]+)"', corpo)[1]
            status, _, _ = self.pedir("POST", "/sair", cookie=sessao, campos={"csrf": token_saida})
            self.assertEqual(status, 303)
            self.assertIn("Acesso privado", self.pedir("GET", "/", cookie=sessao)[2])

    def test_edita_os_mesmos_dados_do_terminal(self):
        import agenda
        import memoria
        import tarefas

        pasta = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(memoria, "ARQUIVO_MEMORIA", pasta / "memoria.json"))
        self.enterContext(patch.object(tarefas, "ARQUIVO_TAREFAS", pasta / "tarefas.sqlite3"))
        self.enterContext(patch.object(agenda, "ARQUIVO_AGENDA", pasta / "agenda.sqlite3"))
        self.servidor.validade = monotonic() + 60
        self.servidor.sessao = "sessao-teste"
        self.servidor.csrf_sessao = "csrf-teste"
        cookie = "__Host-orion-sessao=sessao-teste"

        def enviar(acao, *, sessao=cookie, csrf="csrf-teste", **campos):
            return self.pedir("POST", "/alterar", cookie=sessao, campos={
                "csrf": csrf, "acao": acao, **campos,
            })[0]

        self.assertEqual(enviar("salvar_memoria", sessao="", campo="nome", valor="Teste"), 403)
        self.assertEqual(enviar("salvar_memoria", csrf="errado", campo="nome", valor="Teste"), 403)
        self.assertEqual(memoria.obter_nome(), "")
        self.assertEqual(enviar("salvar_memoria", campo="nome", valor="Pessoa Teste"), 303)
        self.assertEqual(memoria.obter_nome(), "Pessoa Teste")
        self.assertEqual(enviar("consultar", comando="Qual é meu nome?"), 303)
        resposta = self.pedir("GET", "/", cookie=cookie)[2]
        self.assertIn("Seu nome é Pessoa Teste.", resposta)
        self.assertEqual(self.pedir("GET", "/voz.js")[0], 404)
        voz_status, voz_headers, voz_script = self.pedir("GET", "/voz.js", cookie=cookie)
        self.assertEqual(voz_status, 200)
        self.assertIn("text/javascript", voz_headers["Content-Type"])
        self.assertIn("processLocally = local", voz_script)
        self.assertEqual(enviar("criar_tarefa", titulo="Roteiro"), 303)
        self.assertEqual(enviar("editar_tarefa", id="1", titulo="Revisar roteiro"), 303)
        self.assertEqual(enviar("prazo_tarefa", id="1", prazo="2026-12-10"), 303)
        self.assertEqual(enviar("prioridade_tarefa", id="1", prioridade="alta"), 303)
        self.assertEqual(tarefas.listar_tarefas()[0][3:], ("2026-12-10", "alta"))
        self.assertEqual(enviar("concluir_tarefa", id="1"), 303)
        self.assertEqual(tarefas.listar_tarefas()[0][:3], (1, "Revisar roteiro", 1))
        self.assertEqual(enviar("excluir_tarefa", id="1"), 400)
        self.assertEqual(enviar("excluir_tarefa", id="1", confirmar="sim"), 303)
        self.assertFalse(tarefas.listar_tarefas())

        campos = {"titulo": "Gravar episódio", "inicio": "2020-12-10T19:30"}
        self.assertEqual(enviar("criar_agenda", **campos), 400)
        self.assertFalse(agenda.listar_compromissos())
        self.assertEqual(enviar("criar_agenda", confirmar="sim", **campos), 303)
        self.assertEqual(enviar("lembrete_agenda", id="1", minutos="30"), 400)
        self.assertEqual(enviar("lembrete_agenda", id="1", minutos="30", confirmar="sim"), 303)
        self.assertIn("Gravar episódio", self.pedir("GET", "/", cookie=cookie)[2])
        self.assertEqual(enviar("visto_agenda", id="1"), 303)
        self.assertFalse(agenda.consultar_lembretes())
        self.assertEqual(enviar("cancelar_agenda", id="1", confirmar="sim"), 303)
        self.assertFalse(agenda.listar_compromissos())

    def test_sessao_anterior_perde_acesso_apos_redefinicao(self):
        self.servidor.validade = monotonic() + 60
        self.servidor.sessao = "sessao-anterior"
        self.servidor.credencial_da_sessao = b"credencial anterior"
        self.servidor.csrf_sessao = "csrf-anterior"
        cookie = "__Host-orion-sessao=sessao-anterior"
        with (
            patch("orion_web.versao_credencial", return_value=b"credencial atual"),
            patch("orion_web.carregar_memoria") as carregar,
        ):
            self.assertIn("Acesso privado", self.pedir("GET", "/", cookie=cookie)[2])
            status, _, _ = self.pedir(
                "POST", "/alterar", cookie=cookie,
                campos={"csrf": "csrf-anterior", "acao": "criar_tarefa", "titulo": "Teste"},
            )
            self.assertEqual(status, 403)
            carregar.assert_not_called()

    def test_constelacao_so_aparece_apos_login_e_reflete_o_portal(self):
        self.assertNotIn("Constelação", self.pedir("GET", "/")[2])
        self.servidor.validade = monotonic() + 60
        self.servidor.sessao = "sessao-teste"
        cookie = "__Host-orion-sessao=sessao-teste"
        with (
            patch("orion_web.versao_credencial", return_value=None),
            patch("orion_web.carregar_memoria", return_value={}),
            patch("orion_web.listar_tarefas", return_value=[]),
            patch("orion_web.listar_compromissos", return_value=[]),
            patch("orion_web.consultar_lembretes", return_value=[]),
        ):
            for estado in ("Desativado", "Bloqueado", "Disponível"):
                with self.subTest(estado=estado), patch(
                    "orion_web.estado_leitura", return_value=estado,
                ) as consultar:
                    _, _, corpo = self.pedir("GET", "/", cookie=cookie)
                    self.assertIn("Núcleo de Segurança", corpo)
                    self.assertIn(f"{estado} · no terminal", corpo)
                    for destino in ("memoria", "tarefas", "agenda"):
                        self.assertIn(f'href="#{destino}"', corpo)
                        self.assertIn(f'id="{destino}"', corpo)
                    consultar.assert_called_once_with(admin_autenticado=True)
