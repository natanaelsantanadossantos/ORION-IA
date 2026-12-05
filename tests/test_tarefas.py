import io
import sqlite3
from contextlib import closing
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import tarefas
from main import executar_orion


class TarefasTest(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.arquivo = Path(pasta) / "tarefas.local.sqlite3"
        self.enterContext(patch.object(tarefas, "ARQUIVO_TAREFAS", self.arquivo))

    def executar(self, *comandos):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=(*comandos, "sair")), redirect_stdout(saida):
            executar_orion()
        return saida.getvalue()

    def test_crud_e_persistencia_entre_sessoes(self):
        self.assertIn("ainda não tem tarefas", self.executar("tarefas", "sair"))
        self.assertFalse(self.arquivo.exists())
        self.executar("TAREFA CRIAR Revisar roteiro", "tarefa criar Gravar episódio", "sair")
        saida = self.executar("tarefa editar #1 Revisar pauta", "tarefa concluir 1", "tarefas",
                              "tarefa excluir 1", "sair")
        self.assertIn("#1 — Concluída — Revisar pauta", saida)
        self.assertIn("#2 — Pendente — Gravar episódio", saida)
        saida = self.executar("tarefa concluir 1", "tarefa criar Publicar episódio", "tarefas", "sair")
        self.assertIn("Tarefa #1 não encontrada", saida)
        self.assertIn("#3 — Pendente — Publicar episódio", saida)

    def test_recusa_entrada_e_permissao_invalidas(self):
        saida = self.executar("tarefa criar", "tarefa editar -2 Teste", "sair")
        self.assertIn("1 a 200 caracteres", saida)
        self.assertIn("Informe um número", saida)
        with patch("banco_local.autorizar_capacidade", return_value=False):
            self.assertIn("Não consegui acessar", self.executar("tarefa criar Teste", "sair"))
        self.assertFalse(self.arquivo.exists())

    def test_campos_opcionais_e_validacao(self):
        self.executar("tarefa criar Gravar")
        saida = self.executar("tarefa prazo #1 2026-02-30", "tarefa prioridade 1 urgente")
        self.assertIn("data válida", saida)
        self.assertIn("baixa, média, alta ou limpar", saida)
        self.executar("tarefa prazo 1 2028-02-29", "tarefa prioridade 1 MÉDIA")
        self.assertIn("Prazo: 2028-02-29 — Prioridade: média", self.executar("tarefas"))
        self.executar("tarefa prazo 1 limpar", "tarefa prioridade 1 limpar")
        self.assertEqual(tarefas.listar_tarefas(), [(1, "Gravar", 0, None, None)])

    def test_migracao_do_banco_anterior_preserva_tarefa(self):
        with closing(sqlite3.connect(self.arquivo)) as banco, banco:
            banco.execute(
                "CREATE TABLE tarefas (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "titulo TEXT NOT NULL, concluida INTEGER NOT NULL DEFAULT 0)"
            )
            banco.execute("INSERT INTO tarefas (id, titulo, concluida) VALUES (8, 'Roteiro', 1)")
        self.assertIn("#8 — Concluída — Roteiro", self.executar("tarefas"))
        self.executar("tarefa prioridade 8 alta")
        self.assertEqual(tarefas.listar_tarefas(), [(8, "Roteiro", 1, None, "alta")])
        self.assertIn("Tarefa #9 criada", self.executar("tarefa criar Publicar"))
