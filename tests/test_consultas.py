import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from main import executar_orion
from orion_web import aplicar_alteracao


class ConsultasTest(unittest.TestCase):
    def test_painel_e_terminal_compartilham_as_respostas(self):
        comandos = ("Qual é meu nome?", "QUAIS SÃO MINHAS TAREFAS", "meus compromissos", "hora")
        saida = io.StringIO()
        with (
            patch("consultas.obter_nome", return_value="Pessoa Teste"),
            patch("consultas.listar_tarefas", return_value=[(4, "Revisar", 0, None, "media")]),
            patch("consultas.listar_compromissos",
                  return_value=[(8, "Gravar", "2026-12-10T22:30:00+00:00")]),
            patch("consultas.fuso_agenda", return_value=ZoneInfo("America/Sao_Paulo")),
            patch("consultas.datetime", wraps=datetime) as relogio,
            patch("builtins.input", side_effect=(*comandos, "sair")),
            redirect_stdout(saida),
        ):
            relogio.now.return_value = datetime(2026, 12, 10, 12, 30, 45)
            executar_orion()
            for comando in comandos:
                resposta = aplicar_alteracao({"acao": "consultar", "comando": comando})
                for linha in resposta.splitlines():
                    self.assertIn(f"ORION: {linha}\n", saida.getvalue())

    def test_campo_de_consulta_do_painel_nao_executa_alteracoes(self):
        with patch("orion_web.criar_tarefa") as criar:
            resposta = aplicar_alteracao({"acao": "consultar", "comando": "tarefa criar Teste"})
            self.assertIn("Você pode perguntar", resposta)
            criar.assert_not_called()
