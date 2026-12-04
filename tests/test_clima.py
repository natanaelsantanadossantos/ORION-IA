import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from clima import GEOCODIFICACAO, PREVISAO, consultar_clima


LOCAL = {"name": "São Paulo", "admin1": "São Paulo", "country": "Brasil",
         "latitude": -23.55, "longitude": -46.63}
PREVISAO_DIARIA = {"daily": {"time": ["2026-12-03"], "temperature_2m_min": [18],
                           "temperature_2m_max": [26], "precipitation_probability_max": [50]}}


class ClimaTest(unittest.TestCase):
    def setUp(self):
        self.config = self.enterContext(patch.dict(os.environ, {"ORION_PORTAL_LEITURA": "1"}))
        self.memoria = self.enterContext(patch("clima.carregar_memoria", return_value={"cidade": "São Paulo"}))
        self.rede = self.enterContext(patch("internet.obter_pagina"))

    def simular(self, *respostas):
        self.rede.side_effect = [("", "application/json", json.dumps(item)) for item in respostas]

    def test_previsao_com_fonte_data_e_dominios_separados(self):
        self.simular({"results": [LOCAL]}, PREVISAO_DIARIA)
        resultado = consultar_clima(admin_autenticado=True)
        for trecho in ("São Paulo", "03/12/2026", "18 °C", "26 °C", "50%", "Open-Meteo"):
            self.assertIn(trecho, resultado)
        busca, previsao = self.rede.call_args_list
        self.assertEqual(busca.kwargs["dominios"], {GEOCODIFICACAO})
        self.assertEqual(previsao.kwargs["dominios"], {PREVISAO})
        self.assertEqual(parse_qs(urlsplit(busca.args[0]).query)["name"], ["São Paulo"])
        self.assertNotIn("name", parse_qs(urlsplit(previsao.args[0]).query))

    def test_bloqueado_sem_login_ou_sem_cidade(self):
        self.assertIn("Clima desativado", consultar_clima())
        self.memoria.assert_not_called()
        self.memoria.return_value = {}
        self.assertIn("Cadastre sua cidade", consultar_clima(admin_autenticado=True))
        self.rede.assert_not_called()

    def test_locais_homonimos_e_cancelamento(self):
        outro = {**LOCAL, "country": "Outro"}
        self.simular({"results": [LOCAL, outro]})
        with patch("builtins.input", return_value=""), redirect_stdout(io.StringIO()):
            self.assertIn("cancelada", consultar_clima(admin_autenticado=True))
        self.assertEqual(self.rede.call_count, 1)

    def test_sem_resultado_e_falha(self):
        self.simular({})
        self.assertIn("não encontrou", consultar_clima(admin_autenticado=True))
        self.rede.side_effect = TimeoutError
        self.assertIn("Não foi possível", consultar_clima(admin_autenticado=True))
