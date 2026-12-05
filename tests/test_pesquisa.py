import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from main import executar_orion
from pesquisa import pesquisar


class PesquisaTest(unittest.TestCase):
    def setUp(self):
        self.config = self.enterContext(patch.dict(os.environ, {"ORION_PORTAL_LEITURA": "1"}))
        self.rede = self.enterContext(patch("internet.obter_pagina"))

    def simular(self, itens):
        self.rede.return_value = "", "application/json", json.dumps({"query": {"search": itens}})

    def test_saida_pelo_terminal_preserva_tema_e_mostra_fontes(self):
        self.simular([{"pageid": 42, "title": "São Paulo", "snippet": "<b>São Paulo</b> &amp; região."}])
        saida = io.StringIO()
        with (
            patch("builtins.input", side_effect=["entrar admin", "PESQUISAR\u200bSão Paulo", "sair"]),
            patch("main.ler_senha"),
            patch("main.autenticar_administrador", return_value=True),
            redirect_stdout(saida),
        ):
            executar_orion()
        self.assertIn("São Paulo & região.", saida.getvalue())
        self.assertIn("https://pt.wikipedia.org/?curid=42", saida.getvalue())
        chamada = self.rede.call_args
        self.assertEqual(chamada.kwargs["dominios"], {"pt.wikipedia.org"})
        self.assertEqual(parse_qs(urlsplit(chamada.args[0]).query)["srsearch"], ["São Paulo"])

    def test_bloqueia_sem_sessao_ou_sem_opt_in(self):
        self.assertIn("Pesquisa desativada", pesquisar("Python"))
        self.config["ORION_PORTAL_LEITURA"] = "0"
        self.assertIn("Pesquisa desativada", pesquisar("Python", admin_autenticado=True))
        self.rede.assert_not_called()

    def test_sem_resultados_ou_falha(self):
        self.simular([])
        self.assertIn("não retornou resultados", pesquisar("Python", admin_autenticado=True))
        self.rede.side_effect = TimeoutError
        self.assertIn("Não foi possível", pesquisar("Python", admin_autenticado=True))
