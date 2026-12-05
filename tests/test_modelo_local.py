import io
import json
import os
import unittest
from unittest.mock import patch

from consultas import responder_consulta
from modelo_local import classificar_consulta


class ModeloLocalTest(unittest.TestCase):
    def setUp(self):
        self.config = self.enterContext(patch.dict(os.environ, {"ORION_MODELO_LOCAL": "modelo:local"}))
        self.http = self.enterContext(patch("modelo_local.HTTPConnection"))

    def simular(self, categoria):
        resposta = io.BytesIO(json.dumps({"response": json.dumps(categoria)}).encode())
        resposta.status = 200
        self.http.return_value.getresponse.return_value = resposta

    def test_admin_pode_classificar_pergunta_sem_enviar_memoria(self):
        self.simular("nome")
        with patch("consultas.obter_nome", return_value="Pessoa Teste"):
            resultado = responder_consulta("perguntar Como estou registrado?", admin_autenticado=True)
        self.assertEqual(resultado, ("memória", "Seu nome é Pessoa Teste."))
        self.http.assert_called_once_with("127.0.0.1", 11434, timeout=8)
        metodo, rota, corpo, _ = self.http.return_value.request.call_args.args
        self.assertEqual((metodo, rota), ("POST", "/api/generate"))
        self.assertEqual(json.loads(corpo)["prompt"], "Como estou registrado?")
        self.assertNotIn("Pessoa Teste", corpo)

    def test_comando_direto_e_falta_de_autorizacao_nao_usam_modelo(self):
        with patch("consultas.obter_nome", return_value="Pessoa Teste"):
            self.assertEqual(responder_consulta("meu nome")[0], "memória")
        self.assertEqual(responder_consulta("perguntar Como estou registrado?")[0], "segurança")
        self.config["ORION_MODELO_LOCAL"] = ""
        self.assertIsNone(classificar_consulta("Teste", ("nome",)))
        self.http.assert_not_called()

    def test_falha_ou_categoria_invalida_oferece_comandos_diretos(self):
        self.simular("excluir tarefa")
        self.assertIn("comando direto", responder_consulta(
            "perguntar exclua a tarefa", admin_autenticado=True
        )[1])
        self.http.return_value.getresponse.side_effect = TimeoutError
        self.assertIsNone(classificar_consulta("Teste", ("nome",)))
