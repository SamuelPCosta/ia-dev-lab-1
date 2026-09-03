"""Testes unitários para o processador em lote e gerador de relatórios."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.batch_processor import processar_arquivo
from src.models import BatchItem, BatchReport, BatchResultItem, CryptoQuote
from src.report_generator import gerar_relatorio_texto, salvar_relatorio_arquivo


def test_processamento_csv_valido_a(tmp_path: Path) -> None:
    """Valida o processamento de arquivo CSV contendo 100% dos dados válidos (Critério 1)."""
    arquivo_csv = tmp_path / "lote_valido.csv"
    conteudo = (
        "moeda_origem,moeda_destino,valor\n"
        "real,dolar,100.0\n"
        "dolar,real,10.0\n"
        "euro,real,20.0\n"
    )
    arquivo_csv.write_text(conteudo, encoding="utf-8")

    relatorio = processar_arquivo(str(arquivo_csv))

    assert relatorio.total_linhas == 3
    assert relatorio.total_sucesso == 3
    assert relatorio.total_falhas == 0
    assert relatorio.itens[0].valor_destino == pytest.approx(19.0476, rel=1e-3)
    assert relatorio.itens[1].valor_destino == pytest.approx(52.50, rel=1e-3)
    assert relatorio.itens[2].valor_destino == pytest.approx(114.00, rel=1e-3)


def test_processamento_json_valido_b(tmp_path: Path) -> None:
    """Valida o processamento de arquivo JSON válido no formato de lista."""
    arquivo_json = tmp_path / "lote_valido.json"
    conteudo = (
        '[\n'
        '  {"moeda_origem": "real", "moeda_destino": "dolar", "valor": 52.5},\n'
        '  {"moeda_origem": "dolar", "moeda_destino": "euro", "valor": 100.0}\n'
        ']'
    )
    arquivo_json.write_text(conteudo, encoding="utf-8")

    relatorio = processar_arquivo(str(arquivo_json))

    assert relatorio.total_linhas == 2
    assert relatorio.total_sucesso == 2
    assert relatorio.total_falhas == 0


def test_processamento_com_falhas_isoladas_c(tmp_path: Path) -> None:
    """Valida que linhas inválidas geram erro isolado sem interromper o lote (Critério 2)."""
    arquivo_csv = tmp_path / "lote_misto.csv"
    conteudo = (
        "moeda_origem,moeda_destino,valor\n"
        "real,dolar,100.0\n"
        "moeda_inexistente,dolar,50.0\n"
        "real,euro,invalido\n"
        "euro,real,10.0\n"
    )
    arquivo_csv.write_text(conteudo, encoding="utf-8")

    relatorio = processar_arquivo(str(arquivo_csv))

    assert relatorio.total_linhas == 4
    assert relatorio.total_sucesso == 2
    assert relatorio.total_falhas == 2
    assert relatorio.itens[0].status == "SUCESSO"
    assert relatorio.itens[1].status == "ERRO"
    assert "não disponível" in str(relatorio.itens[1].mensagem_erro)
    assert relatorio.itens[2].status == "ERRO"
    assert "não é um número válido" in str(relatorio.itens[2].mensagem_erro)
    assert relatorio.itens[3].status == "SUCESSO"


def test_processamento_com_cripto_d(tmp_path: Path) -> None:
    """Valida lote contendo conversões de criptomoedas com serviço mockado."""
    arquivo_json = tmp_path / "lote_cripto.json"
    conteudo = (
        '[\n'
        '  {"moeda_origem": "bitcoin", "moeda_destino": "real", "valor": 0.5}\n'
        ']'
    )
    arquivo_json.write_text(conteudo, encoding="utf-8")

    crypto_mock = MagicMock()
    crypto_mock.obter_cotacao.return_value = CryptoQuote(
        cripto="BTC",
        moeda_fiat="BRL",
        preco=300000.0,
        origem="MOCK",
    )

    relatorio = processar_arquivo(str(arquivo_json), crypto_service=crypto_mock)

    assert relatorio.total_sucesso == 1
    assert relatorio.itens[0].valor_destino == 150000.0


def test_arquivo_inexistente_e() -> None:
    """Valida erro ao tentar processar arquivo que não existe."""
    with pytest.raises(ValueError, match="Arquivo não encontrado"):
        processar_arquivo("caminho_inexistente_12345.csv")


def test_extensao_nao_suportada_f(tmp_path: Path) -> None:
    """Valida erro quando a extensão do arquivo não for .csv nem .json."""
    arquivo_txt = tmp_path / "teste.txt"
    arquivo_txt.write_text("conteudo", encoding="utf-8")

    with pytest.raises(ValueError, match="não suportada"):
        processar_arquivo(str(arquivo_txt))


def test_arquivo_json_malformatado_g(tmp_path: Path) -> None:
    """Valida erro quando o arquivo JSON possui sintaxe corrompida."""
    arquivo_json = tmp_path / "corrompido.json"
    arquivo_json.write_text("{conteudo invalido json", encoding="utf-8")

    with pytest.raises(ValueError, match="Erro ao analisar arquivo JSON"):
        processar_arquivo(str(arquivo_json))


def test_gerador_e_salvamento_relatorio_h(tmp_path: Path) -> None:
    """Valida a formatação em texto e a exportação do relatório consolidado."""
    arquivo_csv = tmp_path / "dados.csv"
    arquivo_csv.write_text(
        "moeda_origem,moeda_destino,valor\nreal,dolar,10.0\n",
        encoding="utf-8",
    )
    relatorio = processar_arquivo(str(arquivo_csv))
    texto_relatorio = gerar_relatorio_texto(relatorio)

    assert "RELATÓRIO DE PROCESSAMENTO EM LOTE" in texto_relatorio
    assert "Sucessos: 1" in texto_relatorio

    arquivo_saida = tmp_path / "relatorio_saida.txt"
    salvar_relatorio_arquivo(relatorio, str(arquivo_saida))

    assert arquivo_saida.exists()
    assert "RELATÓRIO DE PROCESSAMENTO EM LOTE" in arquivo_saida.read_text(
        encoding="utf-8"
    )


def test_relatorio_formato_cripto_8_casas_i() -> None:
    """Valida que valores convertidos em criptomoedas exibem 8 casas decimais."""
    item_cripto = BatchResultItem(
        linha=1,
        status="SUCESSO",
        moeda_origem="real",
        moeda_destino="btc",
        valor_origem=1000.0,
        valor_destino=0.0033333333,
    )
    relatorio = BatchReport(
        total_linhas=1,
        total_sucesso=1,
        total_falhas=0,
        itens=[item_cripto],
    )
    texto = gerar_relatorio_texto(relatorio)

    assert "0.00333333 BTC" in texto
