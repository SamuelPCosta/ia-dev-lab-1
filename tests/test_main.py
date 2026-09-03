"""Testes unitários para a interface de linha de comando."""

from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.main import formatar_resultado, main
from src.models import CryptoQuote


def test_formatacao_resultado_a() -> None:
    """Valida a formatação de moedas convencionais e criptomoedas."""
    assert formatar_resultado(19.0476, "dolar") == "19.05 DOLAR"
    assert formatar_resultado(0.000123456, "btc") == "0.00012346 BTC"


def test_main_conversao_individual_fiduciaria_b(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Valida o fluxo completo de conversão individual entre moedas fiduciárias."""
    entradas = iter(["1", "real", "dolar", "105.0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    with patch("src.main.obter_taxa_conversao", return_value=(1.0 / 5.25)):
        main()

    saida = saida_capturada.getvalue()
    assert "Resultado da Conversão: 20.00 DOLAR" in saida


def test_main_conversao_individual_cripto_c(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Valida a conversão individual de criptomoeda com mock de cotação."""
    entradas = iter(["1", "bitcoin", "real", "2.0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    crypto_mock = MagicMock()
    crypto_mock.obter_cotacao.return_value = CryptoQuote(
        cripto="BTC",
        moeda_fiat="BRL",
        preco=300000.0,
        origem="MOCK",
    )

    with patch("src.conversor_moeda.obter_crypto_service", return_value=crypto_mock):
        main()

    saida = saida_capturada.getvalue()
    assert "Resultado da Conversão: 600000.00 REAL" in saida


def test_main_processamento_lote_com_salvamento_d(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Valida o fluxo da CLI para processamento de lote e gravação do relatório."""
    arquivo_csv = tmp_path / "lote_cli.csv"
    arquivo_csv.write_text(
        "moeda_origem,moeda_destino,valor\nreal,euro,57.0\n",
        encoding="utf-8",
    )
    arquivo_relatorio = tmp_path / "relatorio_cli.txt"

    entradas = iter(["2", str(arquivo_csv), "s", str(arquivo_relatorio)])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    main()

    saida = saida_capturada.getvalue()
    assert "RELATÓRIO DE PROCESSAMENTO EM LOTE" in saida
    assert "Sucessos: 1" in saida
    assert arquivo_relatorio.exists()


def test_main_opcao_invalida_e(monkeypatch: pytest.MonkeyPatch) -> None:
    """Valida a exibição de mensagem de erro ao informar opção inexistente no menu."""
    entradas = iter(["99"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    main()

    saida = saida_capturada.getvalue()
    assert "Erro: Opção '99' inválida." in saida


def test_main_opcao_sair_f(monkeypatch: pytest.MonkeyPatch) -> None:
    """Valida o encerramento gracioso ao selecionar a opção sair."""
    entradas = iter(["0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    main()

    saida = saida_capturada.getvalue()
    assert "Encerrando a aplicação." in saida


def test_main_valor_invalido_g(monkeypatch: pytest.MonkeyPatch) -> None:
    """Valida tratamento de erro ao fornecer valor numérico inválido."""
    entradas = iter(["1", "real", "dolar", "invalido"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    saida_capturada = StringIO()
    monkeypatch.setattr("sys.stdout", saida_capturada)

    main()

    saida = saida_capturada.getvalue()
    assert "não é um número válido" in saida
