import io
import re
import unittest
from http.client import HTTPResponse
from types import SimpleNamespace
from unittest.mock import Mock, patch
from urllib.parse import urlencode

from orion_web import PainelOrion


class WebTest(unittest.TestCase):
    def setUp(self):
        self.servidor = SimpleNamespace(
            validade=0, sessao=None, csrf_sessao=None, bloqueado_ate=0, falhas=0,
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
