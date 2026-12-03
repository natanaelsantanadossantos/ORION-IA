import io
import stat
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import administrador
from main import executar_orion


class AdministradorTest(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.arquivo = Path(pasta) / "administrador.local.json"
        self.enterContext(patch.object(administrador, "ARQUIVO_ADMIN", self.arquivo))
        self.senha = "frase fictícia de teste"

    def test_cadastro_exclusivo_e_senha(self):
        self.assertFalse(administrador.autenticar_administrador(self.senha))
        administrador.cadastrar_administrador(self.senha)
        original = self.arquivo.read_bytes()
        self.assertNotIn(self.senha.encode(), original)
        self.assertEqual(stat.S_IMODE(self.arquivo.stat().st_mode), 0o600)
        with self.assertRaises(FileExistsError):
            administrador.cadastrar_administrador("outra frase de teste")
        self.assertEqual(self.arquivo.read_bytes(), original)
        self.assertFalse(administrador.autenticar_administrador("senha incorreta"))
        self.assertTrue(administrador.autenticar_administrador(self.senha))

    def test_painel_exige_sessao_e_logout_revoga(self):
        administrador.cadastrar_administrador(self.senha)
        saida = io.StringIO()
        comandos = ["painel admin", "entrar admin", "painel admin", "entrar admin",
                    "PAINEL  ADMIN", "sair admin", "painel admin", "sair"]
        with (
            patch("builtins.input", side_effect=comandos),
            patch("main.ler_senha", side_effect=["errada", self.senha]),
            redirect_stdout(saida),
        ):
            executar_orion()
        texto = saida.getvalue()
        self.assertEqual(texto.count("Acesso negado. Use entrar admin."), 3)
        self.assertEqual(texto.count("Administrador autenticado neste terminal."), 1)

    def test_credencial_invalida_bloqueia_acesso(self):
        self.arquivo.write_text('{"versao":1,"sal":false}', encoding="utf-8")
        self.assertFalse(administrador.autenticar_administrador(self.senha))

    def test_redefinicao_preserva_cadastro_em_caso_de_falha(self):
        nova = "nova frase fictícia de teste"
        administrador.cadastrar_administrador(self.senha)
        antes = administrador.versao_credencial()
        with patch.object(administrador.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                administrador.redefinir_administrador(nova)
        self.assertEqual(administrador.versao_credencial(), antes)
        self.assertTrue(administrador.autenticar_administrador(self.senha))
        administrador.redefinir_administrador(nova)
        self.assertNotEqual(administrador.versao_credencial(), antes)
        self.assertFalse(administrador.autenticar_administrador(self.senha))
        self.assertTrue(administrador.autenticar_administrador(nova))
        self.assertEqual(stat.S_IMODE(self.arquivo.stat().st_mode), 0o600)

    def test_redefinir_sem_cadastro_nao_cria_credencial(self):
        with self.assertRaises(FileNotFoundError):
            administrador.redefinir_administrador(self.senha)
        self.assertFalse(self.arquivo.exists())
