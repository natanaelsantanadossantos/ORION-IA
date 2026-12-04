"""Previsão diária da Open-Meteo consultada por meio do Portal Seguro."""

import math
from datetime import date
from http.client import HTTPException

from internet import ErroPortal, consultar_json, leitura_habilitada, motivo_falha_rede, texto_seguro
from memoria import carregar_memoria
from seguranca import autorizar_capacidade


GEOCODIFICACAO = "geocoding-api.open-meteo.com"
PREVISAO = "api.open-meteo.com"


def coordenada(valor, limite):
    if type(valor) not in (int, float) or abs(valor) > limite or not math.isfinite(valor):
        raise ValueError("Coordenada inválida")
    return valor


def rotulo_local(local):
    return ", ".join(
        texto_seguro(local[chave], 80)
        for chave in ("name", "admin1", "country")
        if isinstance(local.get(chave), str) and local[chave].strip()
    )


def selecionar_local(locais):
    if len(locais) == 1:
        return locais[0]
    print("ORION: Encontrei mais de um local. Escolha o número ou pressione Enter para cancelar.")
    for numero, local in enumerate(locais, 1):
        print(f"{numero}. {rotulo_local(local)}")
    escolha = input("Local: ").strip()
    return next((local for numero, local in enumerate(locais, 1) if escolha == str(numero)), None)


def consultar_clima(*, admin_autenticado=False):
    if (
        not admin_autenticado
        or not leitura_habilitada()
        or not autorizar_capacidade("portal", "consultar_clima")
    ):
        return "Clima desativado. Habilite o Portal Seguro e entre como administrador."

    cidade = carregar_memoria().get("cidade", "").strip()
    if not cidade:
        return "Cadastre sua cidade com lembrar cidade <nome> antes de consultar o clima."

    try:
        busca = consultar_json(
            GEOCODIFICACAO, "/v1/search", {"name": cidade, "count": 5, "language": "pt"}
        )
        locais = busca.get("results", [])[:5]
        if not locais:
            return "A Open-Meteo não encontrou a cidade cadastrada."
        local = selecionar_local(locais)
        if local is None:
            return "Consulta de clima cancelada."

        previsao = consultar_json(
            PREVISAO,
            "/v1/forecast",
            {
                "latitude": coordenada(local["latitude"], 90),
                "longitude": coordenada(local["longitude"], 180),
                "daily": "temperature_2m_min,temperature_2m_max,precipitation_probability_max",
                "temperature_unit": "celsius",
                "timezone": "auto",
                "forecast_days": 1,
            },
        )
        diario = previsao["daily"]
        dia = date.fromisoformat(diario["time"][0])
        minima = diario["temperature_2m_min"][0]
        maxima = diario["temperature_2m_max"][0]
        chuva = diario["precipitation_probability_max"][0]
        if (
            any(type(valor) not in (int, float) or not math.isfinite(valor)
                for valor in (minima, maxima, chuva))
            or minima > maxima
            or not 0 <= chuva <= 100
        ):
            raise ValueError("Previsão incompleta")
        return (
            f"Previsão para {rotulo_local(local)} em {dia:%d/%m/%Y}: "
            f"mínima {minima:g} °C, máxima {maxima:g} °C, "
            f"probabilidade máxima de chuva {chuva:g}%.\n"
            "Fonte: Open-Meteo (https://open-meteo.com/)."
        )
    except ErroPortal as erro:
        return f"Consulta interrompida pelo Portal Seguro. {erro}"
    except (AttributeError, HTTPException, IndexError, KeyError, OSError, TypeError,
            ValueError, LookupError, OverflowError) as erro:
        return f"Não foi possível obter a previsão da Open-Meteo agora. {motivo_falha_rede(erro)}"
