import io
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from main import executar_orion


class ConstelacaoTest(unittest.TestCase):
    def test_estados_do_portal_e_da_sessao_no_terminal(self):
        for leitura, login, estado in (
            ("0", False, "Desativado"),
            ("1", False, "Bloqueado"),
            ("1", True, "Disponível"),
        ):
            with self.subTest(leitura=leitura, login=login):
                comandos = ["entrar admin"] if login else []
                comandos += [" CONSTELAÇÃO ", "sair"]
                saida = io.StringIO()
                with (
                    patch.dict(os.environ, {"ORION_PORTAL_LEITURA": leitura}),
                    patch("builtins.input", side_effect=comandos),
                    patch("main.ler_senha"),
                    patch("main.autenticar_administrador", return_value=login),
                    patch("internet.obter_pagina") as rede,
                    redirect_stdout(saida),
                ):
                    executar_orion()
                rede.assert_not_called()
                texto = saida.getvalue()
                self.assertIn("Núcleo de Segurança — Ativo, estrela principal", texto)
                self.assertIn(f"Portal Seguro de Internet — {estado}", texto)
                self.assertIn("Aprendizado — Indisponível", texto)
                estado_admin = "Sessão ativa" if login else "Bloqueado até o login"
                self.assertIn(f"Administração — {estado_admin}", texto)
