"""Testes unitários para o módulo de criptomoedas com fallback."""

import io
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from src.crypto_service import CryptoService
from src.models import CryptoQuote


def test_crypto_sucesso_primaria_a() -> None:
    """Valida consulta com sucesso na API primária."""
    servico = CryptoService()
    resposta_mock = MagicMock()
    resposta_mock.read.return_value = b'{"BTCBRL": {"bid": "350000.50"}}'
    resposta_mock.status = 200
    resposta_mock.__enter__.return_value = resposta_mock
    resposta_mock.__exit__.return_value = None

    with patch("urllib.request.urlopen", return_value=resposta_mock):
        cotacao = servico.obter_cotacao("bitcoin", "BRL")

    assert isinstance(cotacao, CryptoQuote)
    assert cotacao.cripto == "BTC"
    assert cotacao.moeda_fiat == "BRL"
    assert cotacao.preco == 350000.50
    assert cotacao.origem == "API_PRIMARIA"


def test_crypto_fallback_erro_500_b() -> None:
    """Valida fallback para API secundária quando a primária retorna erro 500."""
    servico = CryptoService()
    erro_500 = urllib.error.HTTPError(
        url="http://teste.com",
        code=500,
        msg="Internal Server Error",
        hdrs={},
        fp=io.BytesIO(b""),
    )
    resposta_secundaria_mock = MagicMock()
    resposta_secundaria_mock.read.return_value = (
        b'{"data": {"amount": "349900.00"}}'
    )
    resposta_secundaria_mock.status = 200
    resposta_secundaria_mock.__enter__.return_value = resposta_secundaria_mock
    resposta_secundaria_mock.__exit__.return_value = None

    with patch(
        "urllib.request.urlopen",
        side_effect=[erro_500, resposta_secundaria_mock],
    ):
        cotacao = servico.obter_cotacao("BTC", "BRL")

    assert cotacao.preco == 349900.00
    assert cotacao.origem == "API_SECUNDARIA"


def test_crypto_fallback_timeout_c() -> None:
    """Valida fallback para API secundária quando ocorre timeout na primária."""
    servico = CryptoService()
    resposta_secundaria_mock = MagicMock()
    resposta_secundaria_mock.read.return_value = (
        b'{"data": {"amount": "65000.00"}}'
    )
    resposta_secundaria_mock.status = 200
    resposta_secundaria_mock.__enter__.return_value = resposta_secundaria_mock
    resposta_secundaria_mock.__exit__.return_value = None

    with patch(
        "urllib.request.urlopen",
        side_effect=[TimeoutError("Timeout excedido"), resposta_secundaria_mock],
    ):
        cotacao = servico.obter_cotacao("BTC", "USD")

    assert cotacao.preco == 65000.00
    assert cotacao.origem == "API_SECUNDARIA"


def test_crypto_fallback_rate_limit_429_d() -> None:
    """Valida fallback para API secundária em caso de rate limiting (HTTP 429)."""
    servico = CryptoService()
    erro_429 = urllib.error.HTTPError(
        url="http://teste.com",
        code=429,
        msg="Too Many Requests",
        hdrs={},
        fp=io.BytesIO(b""),
    )
    resposta_secundaria_mock = MagicMock()
    resposta_secundaria_mock.read.return_value = (
        b'{"data": {"amount": "18000.00"}}'
    )
    resposta_secundaria_mock.status = 200
    resposta_secundaria_mock.__enter__.return_value = resposta_secundaria_mock
    resposta_secundaria_mock.__exit__.return_value = None

    with patch(
        "urllib.request.urlopen",
        side_effect=[erro_429, resposta_secundaria_mock],
    ):
        cotacao = servico.obter_cotacao("ETH", "BRL")

    assert cotacao.preco == 18000.00
    assert cotacao.origem == "API_SECUNDARIA"


def test_crypto_ambas_falham_e() -> None:
    """Verifica lançamento de ValueError quando ambas as APIs de cripto falham."""
    servico = CryptoService()
    erro_conexao = urllib.error.URLError("Falha de conexão")

    with patch("urllib.request.urlopen", side_effect=erro_conexao):
        with pytest.raises(ValueError, match="Falha ao obter cotação"):
            servico.obter_cotacao("BTC", "BRL")


def test_crypto_moeda_nao_suportada_f() -> None:
    """Verifica erro ao tentar consultar criptomoeda inválida ou não suportada."""
    servico = CryptoService()
    with pytest.raises(ValueError, match="não suportada"):
        servico.obter_cotacao("DOGE", "BRL")


def test_crypto_preco_invalido_g() -> None:
    """Verifica tratamento de erro quando API retorna preço menor ou igual a zero."""
    servico = CryptoService()
    resposta_mock = MagicMock()
    resposta_mock.read.return_value = b'{"BTCBRL": {"bid": "0.0"}}'
    resposta_mock.status = 200
    resposta_mock.__enter__.return_value = resposta_mock
    resposta_mock.__exit__.return_value = None

    with patch("urllib.request.urlopen", return_value=resposta_mock):
        with pytest.raises(ValueError):
            servico.consultar_api_primaria("BTC", "BRL")
