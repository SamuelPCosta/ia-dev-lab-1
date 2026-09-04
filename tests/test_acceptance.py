"""Testes de aceitação para validação ponta a ponta dos critérios de aceite."""

import io
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.batch_processor import processar_arquivo
from src.conversor_moeda import converter_moeda, obter_taxa_conversao
from src.crypto_service import CryptoService
from src.report_generator import gerar_relatorio_texto


def test_criterio_1_conversao_em_lote_sucesso_a(tmp_path: Path) -> None:
    """Critério 1: Conversão em lote bem-sucedida a partir de arquivo CSV."""
    caminho_csv = tmp_path / "lote_criterio_1.csv"
    caminho_csv.write_text(
        "moeda_origem,moeda_destino,valor\n"
        "real,dolar,105.0\n"
        "dolar,real,20.0\n"
        "euro,real,10.0\n",
        encoding="utf-8",
    )

    relatorio = processar_arquivo(str(caminho_csv))
    relatorio_texto = gerar_relatorio_texto(relatorio)

    assert relatorio.total_linhas == 3
    assert relatorio.total_sucesso == 3
    assert relatorio.total_falhas == 0
    assert relatorio.itens[0].valor_destino == pytest.approx(20.0, rel=1e-3)
    assert relatorio.itens[1].valor_destino == pytest.approx(105.0, rel=1e-3)
    assert relatorio.itens[2].valor_destino == pytest.approx(57.0, rel=1e-3)
    assert "Taxa de sucesso: 100.0%" in relatorio_texto


def test_criterio_2_tratamento_linha_invalida_lote_b(tmp_path: Path) -> None:
    """Critério 2: Isolamento de falha em linhas corrompidas no lote."""
    caminho_csv = tmp_path / "lote_criterio_2.csv"
    caminho_csv.write_text(
        "moeda_origem,moeda_destino,valor\n"
        "real,dolar,105.0\n"
        "moeda_inexistente,dolar,50.0\n"
        "euro,real,10.0\n",
        encoding="utf-8",
    )

    relatorio = processar_arquivo(str(caminho_csv))
    relatorio_texto = gerar_relatorio_texto(relatorio)

    assert relatorio.total_linhas == 3
    assert relatorio.total_sucesso == 2
    assert relatorio.total_falhas == 1
    assert relatorio.itens[0].status == "SUCESSO"
    assert relatorio.itens[0].valor_destino == pytest.approx(20.0, rel=1e-3)
    assert relatorio.itens[1].status == "ERRO"
    assert "não disponível" in str(relatorio.itens[1].mensagem_erro)
    assert relatorio.itens[2].status == "SUCESSO"
    assert relatorio.itens[2].valor_destino == pytest.approx(57.0, rel=1e-3)
    assert "Sucessos: 2" in relatorio_texto
    assert "Falhas: 1" in relatorio_texto


def test_criterio_3_cripto_fallback_automatico_c() -> None:
    """Critério 3: Suporte a criptomoeda com chaveamento de fallback automático."""
    servico = CryptoService()
    erro_503 = urllib.error.HTTPError(
        url="http://awesomeapi.com",
        code=503,
        msg="Service Unavailable",
        hdrs={},
        fp=io.BytesIO(b""),
    )
    resposta_secundaria = MagicMock()
    resposta_secundaria.read.return_value = (
        b'{"data": {"amount": "360000.00"}}'
    )
    resposta_secundaria.status = 200
    resposta_secundaria.__enter__.return_value = resposta_secundaria
    resposta_secundaria.__exit__.return_value = None

    with patch(
        "urllib.request.urlopen",
        side_effect=[erro_503, resposta_secundaria],
    ):
        cotacao = servico.obter_cotacao("bitcoin", "BRL")

    assert cotacao.origem == "API_SECUNDARIA"
    assert cotacao.preco == 360000.00


def test_criterio_3_cripto_conversao_end_to_end_d() -> None:
    """Critério 3: Conversão de valor com criptomoeda usando fallback ativo."""
    servico = CryptoService()
    erro_timeout = TimeoutError("Timeout na API primária")

    resposta_secundaria = MagicMock()
    resposta_secundaria.read.return_value = (
        b'{"data": {"amount": "350000.00"}}'
    )
    resposta_secundaria.status = 200
    resposta_secundaria.__enter__.return_value = resposta_secundaria
    resposta_secundaria.__exit__.return_value = None

    with patch(
        "urllib.request.urlopen",
        side_effect=[erro_timeout, resposta_secundaria],
    ):
        taxa = obter_taxa_conversao("bitcoin", "real", crypto_service=servico)
        resultado = converter_moeda(0.5, taxa)

    assert taxa == 350000.0
    assert resultado == 175000.0
