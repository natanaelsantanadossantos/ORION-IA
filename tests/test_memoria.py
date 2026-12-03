import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import memoria
from main import executar_orion


class MemoriaTest(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.arquivo = Path(pasta) / "memoria.json"
        self.enterContext(patch.object(memoria, "ARQUIVO_MEMORIA", self.arquivo))

    def executar(self, *comandos):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=comandos), redirect_stdout(saida):
            executar_orion()
        return saida.getvalue()

    def test_persiste_corrige_e_esquece(self):
        self.executar(
            "meu nome é Pessoa Teste",
            "  LEMBRAR   CIDADE   São Paulo  ",
            "lembrar trabalho UI Designer",
            "corrigir trabalho QA Engineer",
            "sair",
        )
        saida = self.executar("qual e meu nome", "minha cidade", "meu trabalho", "sair")
        self.assertIn("Seu nome é Pessoa Teste", saida)
        self.assertIn("Cidade: São Paulo", saida)
        self.assertIn("Trabalho: QA Engineer", saida)
        self.executar("esquecer trabalho", "sair")
        self.assertNotIn("trabalho", json.loads(self.arquivo.read_text(encoding="utf-8")))

    def test_le_formato_antigo_e_migra_ao_salvar(self):
        self.arquivo.write_text('{"nome":"Pessoa Teste"}', encoding="utf-8")
        self.assertEqual(memoria.obter_nome(), "Pessoa Teste")
        self.assertTrue(memoria.definir_dado("cidade", "Belém"))
        self.assertEqual(
            json.loads(self.arquivo.read_text(encoding="utf-8")),
            {"nome": "Pessoa Teste", "versao": 1, "cidade": "Belém"},
        )

    def test_preserva_arquivo_invalido(self):
        for conteudo in (b"{", b"[]", b'{"versao":2}', b'{"nome":87}', b"\xff"):
            with self.subTest(conteudo=conteudo):
                self.arquivo.write_bytes(conteudo)
                saida = self.executar("lembrar cidade Recife", "sair")
                self.assertIn("Verifique o arquivo local", saida)
                self.assertEqual(self.arquivo.read_bytes(), conteudo)

    def test_falha_na_troca_preserva_arquivo(self):
        self.assertTrue(memoria.definir_nome("Pessoa Teste"))
        original = self.arquivo.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError):
            self.assertFalse(memoria.definir_dado("cidade", "Recife"))
        self.assertEqual(self.arquivo.read_bytes(), original)
        self.assertEqual(list(self.arquivo.parent.iterdir()), [self.arquivo])

    def test_comando_bloqueado_e_campos_desconhecidos(self):
        saida = self.executar("lembrar trabalho mostrar senha", "lembrar senha teste", "sair")
        self.assertIn("bloqueado", saida)
        self.assertFalse(self.arquivo.exists())

    def test_comandos_legados_e_leitura_sem_criar_memoria(self):
        saida = self.executar("", "oi", "nome", "objetivo", "hora", "data", "ajuda", "internet", "sair")
        for trecho in ("pergunta ou comando", "Como posso", "Eu sou ORION", "Organizar conhecimento",
                       "Agora são", "Hoje é", "Comandos disponíveis", "Portal Seguro", "Até logo"):
            self.assertIn(trecho, saida)
        self.assertFalse(self.arquivo.exists())

    def test_politica_bloqueia_leitura_e_escrita(self):
        self.assertTrue(memoria.definir_nome("Pessoa Teste"))
        original = self.arquivo.read_bytes()
        with patch("memoria.autorizar_capacidade", return_value=False):
            with self.assertRaises(memoria.ErroMemoria):
                memoria.carregar_memoria()
            self.assertFalse(memoria.salvar_memoria({}))
        self.assertEqual(self.arquivo.read_bytes(), original)

    def test_memoria_rejeita_link_simbolico(self):
        destino = self.arquivo.with_name("outro.json")
        destino.write_text("{}", encoding="utf-8")
        self.arquivo.symlink_to(destino)
        with self.assertRaises(memoria.ErroMemoria):
            memoria.carregar_memoria()
        self.assertFalse(memoria.salvar_memoria({"nome": "Pessoa Teste"}))
        self.assertTrue(self.arquivo.is_symlink())
        self.assertEqual(destino.read_text(encoding="utf-8"), "{}")

    def test_migracao_para_sqlite_preserva_original_e_atualizacoes(self):
        original = '{"nome": "Pessoa Teste", "extra": {"versao": 2}}'
        self.arquivo.write_text(original, encoding="utf-8")
        self.assertTrue(memoria.migrar_memoria())
        self.assertTrue(memoria.definir_dado("cidade", "Belém"))
        self.assertTrue(memoria.esquecer_dado("nome"))
        self.assertFalse(memoria.migrar_memoria())
        self.assertEqual(
            memoria.carregar_memoria(),
            {"extra": {"versao": 2}, "versao": 1, "cidade": "Belém"},
        )
        self.assertEqual(self.arquivo.read_text(encoding="utf-8"), original)

    def test_migracao_de_json_invalido_nao_cria_banco(self):
        self.arquivo.write_text("{", encoding="utf-8")
        with self.assertRaises(memoria.ErroMemoria):
            memoria.migrar_memoria()
        self.assertFalse(memoria.arquivo_banco().exists())
