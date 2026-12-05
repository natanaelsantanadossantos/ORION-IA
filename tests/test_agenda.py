import io
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import agenda
from main import executar_orion


class AgendaTest(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.arquivo = Path(pasta) / "agenda.local.sqlite3"
        self.enterContext(patch.object(agenda, "ARQUIVO_AGENDA", self.arquivo))
        self.enterContext(patch.dict(os.environ, {"ORION_FUSO_HORARIO": "America/Sao_Paulo"}))

    def executar(self, *comandos):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=(*comandos, "sair")), redirect_stdout(saida):
            executar_orion()
        return saida.getvalue()

    def test_alteracoes_confirmadas_e_persistencia(self):
        criar = "agenda criar 2026-12-10 19:30 Gravar podcast"
        self.assertIn("não foi criado", self.executar(criar, "n"))
        self.assertFalse(self.arquivo.exists())
        self.assertIn("Compromisso #1 registrado", self.executar(criar, "sim"))
        self.assertIn("#1 — 2026-12-10 19:30 — Gravar podcast", self.executar("agenda"))
        self.assertIn("foi mantido", self.executar("agenda cancelar 1", "não"))
        self.assertIn("Compromisso #1 cancelado", self.executar("agenda cancelar 1", "s"))
        self.assertIn("ainda não tem compromissos", self.executar("agenda"))

    def test_fuso_e_horarios_invalidos(self):
        self.assertIn("data e hora válidas", self.executar("agenda criar 2026-02-30 19:30 Teste"))
        self.assertFalse(self.arquivo.exists())
        self.executar("agenda criar 2026-12-10 19:30 Gravar", "sim")
        with patch.dict(os.environ, {"ORION_FUSO_HORARIO": "UTC"}):
            self.assertIn("2026-12-10 22:30", self.executar("agenda"))
        with patch.dict(os.environ, {"ORION_FUSO_HORARIO": "America/New_York"}):
            self.assertIn("inexistente ou ambíguo",
                          self.executar("agenda criar 2026-11-01 01:30 Teste"))

    def test_lembrete_pendente_persiste_ate_ser_visto(self):
        self.executar("agenda criar 2020-01-01 10:00 Gravar", "sim")
        self.assertIn("não foi alterado", self.executar("agenda lembrete 1 30", "não"))
        self.assertEqual(agenda.consultar_lembretes(), [])
        self.assertIn("registrado", self.executar("agenda lembrete 1 30", "sim"))
        self.assertIn("Lembrete #1 — Horário já alcançado", self.executar())
        self.assertIn("marcado como visto", self.executar("agenda visto 1"))
        self.assertIn("Nenhum lembrete pendente", self.executar("agenda lembretes"))
        self.assertIn("Gravar", self.executar("agenda"))

    def test_aviso_futuro_e_compromisso_cancelado(self):
        self.executar("agenda criar 2099-01-01 10:00 Gravar", "sim")
        self.executar("agenda lembrete 1 0", "sim")
        self.assertIn("Não há lembrete pendente", self.executar("agenda visto 1"))
        self.executar("agenda criar 2020-01-01 10:00 Editar", "sim")
        self.executar("agenda lembrete 2 0", "sim")
        self.assertEqual(len(agenda.consultar_lembretes()), 1)
        self.executar("agenda cancelar 2", "sim")
        self.assertEqual(agenda.consultar_lembretes(), [])
