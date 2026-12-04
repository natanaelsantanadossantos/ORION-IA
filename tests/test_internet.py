import io
import os
import socket
import unittest
from email.message import Message
from unittest.mock import patch

import internet


URL = "https://docs.python.org/pt-br/3/"
IP_PUBLICO = "93.184.216.34"


class Resposta(io.BytesIO):
    def __init__(self, corpo=b"", *, status=200, destino=None):
        super().__init__(corpo)
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = "text/html; charset=utf-8"
        if destino:
            self.headers["Location"] = destino


class InternetTest(unittest.TestCase):
    def setUp(self):
        self.config = self.enterContext(patch.dict(os.environ, {"ORION_PORTAL_LEITURA": "1"}))
        self.dns = self.enterContext(patch(
            "internet.socket.getaddrinfo",
            return_value=[(socket.AF_INET, socket.SOCK_STREAM, 6, "", (IP_PUBLICO, 443))],
        ))
        self.conexao = self.enterContext(patch("internet.ConexaoValidada"))

    def consultar(self, url=URL):
        return internet.consultar_pagina(url, admin_autenticado=True)

    def test_leitura_com_redirecionamento_autorizado(self):
        self.conexao.return_value.getresponse.side_effect = [
            Resposta(status=302, destino="/3/"),
            Resposta(
                b'<title>Python</title><meta property="article:published_time" '
                b'content="2026-01-02"><p>Documentacao.</p><script>codigo</script>'
            ),
        ]
        resultado = self.consultar()
        self.assertIn("Fonte: https://docs.python.org/3/", resultado)
        self.assertIn("Data: 2026-01-02", resultado)
        self.assertIn("Trecho da fonte: Documentacao.", resultado)
        self.assertNotIn("codigo", resultado)
        self.assertEqual(self.conexao.call_count, 2)
        self.conexao.assert_called_with("docs.python.org", IP_PUBLICO)
        self.assertEqual(self.conexao.return_value.request.call_args.args[:2], ("GET", "/3/"))

    def test_desativado_ou_sem_admin_nao_faz_rede(self):
        self.assertIn("Leitura desativada", internet.consultar_pagina(URL))
        self.config["ORION_PORTAL_LEITURA"] = "0"
        self.assertIn("Leitura desativada", self.consultar())
        self.dns.assert_not_called()
        self.conexao.assert_not_called()

    def test_url_e_redirecionamento_fora_da_lista(self):
        for url in (
            "http://docs.python.org/",
            "https://docs.python.org.example.com/",
            "https://usuario@docs.python.org/",
            "https://docs.python.org:444/",
        ):
            with self.subTest(url=url):
                self.assertIn("domínio autorizado", self.consultar(url))
        self.dns.assert_not_called()
        self.conexao.return_value.getresponse.return_value = Resposta(
            status=302, destino="https://127.0.0.1/"
        )
        self.assertIn("domínio autorizado", self.consultar())
        self.conexao.assert_called_once()

    def test_dns_privado_bloqueia_conexao(self):
        self.dns.return_value.append(
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))
        )
        self.assertIn("destino da consulta foi bloqueado", self.consultar())
        self.conexao.assert_not_called()

    def test_tamanho_timeout_e_tipo(self):
        self.conexao.return_value.getresponse.return_value = Resposta(
            b"a" * (internet.LIMITE_BYTES + 1)
        )
        self.assertIn("limite de tamanho", self.consultar())
        binario = Resposta(b"arquivo")
        binario.headers.replace_header("Content-Type", "application/octet-stream")
        self.conexao.return_value.getresponse.return_value = binario
        self.assertIn("tipo de conteúdo inesperado", self.consultar())
        self.conexao.return_value.getresponse.side_effect = TimeoutError
        self.assertIn("Não foi possível ler", self.consultar())

    def test_erro_de_rede_mostra_diagnostico_sem_detalhes_internos(self):
        for erro, mensagem in (
            (ConnectionRefusedError("detalhe interno"), "HTTPS foi recusada"),
            (socket.gaierror("detalhe interno"), "DNS"),
            (TimeoutError("detalhe interno"), "tempo limite"),
        ):
            with self.subTest(erro=type(erro)):
                self.conexao.return_value.getresponse.side_effect = erro
                resultado = self.consultar()
                self.assertIn(mensagem, resultado)
                self.assertNotIn("detalhe interno", resultado)
