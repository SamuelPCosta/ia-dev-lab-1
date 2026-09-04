"""Testes do conversor de moedas."""

from unittest.mock import MagicMock, patch

import pytest

from src.conversor_moeda import (
    converter_moeda,
    obter_taxa_conversao,
    obter_taxa_dinamica_api,
)


def test_converte_moeda_a() -> None:
    """Verifica a conversão de um valor monetário."""
    assert converter_moeda(10.0, 5.25) == 52.5


def test_rejeita_taxa_zero_b() -> None:
    """Verifica que uma taxa zero não é aceita."""
    with pytest.raises(ValueError):
        converter_moeda(10.0, 0.0)


def test_obtem_taxa_estatica_c() -> None:
    """Verifica a obtenção da taxa padrão sem uso da API externa."""
    assert obter_taxa_conversao("dólar", "real", usar_api_dinamica=False) == 5.25


def test_obtem_taxa_dinamica_api_d() -> None:
    """Verifica a consulta dinâmica de cotação via API externa."""
    resposta_mock = MagicMock()
    resposta_mock.read.return_value = b'{"USDBRL": {"bid": "5.50"}}'
    resposta_mock.status = 200
    resposta_mock.__enter__.return_value = resposta_mock
    resposta_mock.__exit__.return_value = None

    with patch("urllib.request.urlopen", return_value=resposta_mock):
        taxa = obter_taxa_dinamica_api("dolar")

    assert taxa == 5.50


def test_taxa_dinamica_fallback_offline_e() -> None:
    """Verifica fallback para taxa padrão quando a API externa está offline."""
    with patch("urllib.request.urlopen", side_effect=Exception("Offline")):
        taxa = obter_taxa_conversao("dólar", "real", usar_api_dinamica=True)

    assert taxa == 5.25


def test_moeda_invalida_lanca_erro_f() -> None:
    """Verifica lançamento de ValueError para moedas inválidas."""
    with pytest.raises(ValueError, match="não disponível"):
        obter_taxa_conversao("moeda_inexistente", "real", usar_api_dinamica=False)
