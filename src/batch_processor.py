"""Módulo de processamento de conversões monetárias em lote via arquivos CSV e JSON."""

import csv
import json
import os
from typing import Any, Optional

from src.conversor_moeda import converter_moeda, obter_taxa_conversao
from src.crypto_service import CryptoService, obter_crypto_service
from src.models import BatchItem, BatchReport, BatchResultItem


def ler_arquivo_csv(caminho_arquivo: str) -> list[tuple[int, dict[str, Any]]]:
    """Lê um arquivo CSV e extrai os registros com suas respectivas linhas.

    Args:
        caminho_arquivo: Caminho do arquivo CSV no sistema de arquivos.

    Returns:
        Lista de tuplas contendo o número da linha no arquivo e o dicionário de campos.

    Raises:
        ValueError: Se o arquivo não existir ou for inválido.
    """
    if not os.path.exists(caminho_arquivo):
        raise ValueError(f"Arquivo não encontrado: {caminho_arquivo}")

    registros: list[tuple[int, dict[str, Any]]] = []
    try:
        with open(caminho_arquivo, mode="r", encoding="utf-8-sig") as arquivo:
            leitor = csv.reader(arquivo)
            cabecalho = next(leitor, None)
            if not cabecalho:
                raise ValueError("Arquivo CSV vazio ou sem cabeçalho.")

            chaves = [coluna.strip().lower() for coluna in cabecalho]
            for num_linha, linha in enumerate(leitor, start=2):
                if not linha or all(not celula.strip() for celula in linha):
                    continue
                dicionario_linha = {
                    chaves[i]: linha[i].strip()
                    for i in range(min(len(chaves), len(linha)))
                }
                registros.append((num_linha, dicionario_linha))
    except Exception as erro:
        if isinstance(erro, ValueError):
            raise erro
        raise ValueError(f"Erro ao ler arquivo CSV: {erro}")

    return registros


def ler_arquivo_json(caminho_arquivo: str) -> list[tuple[int, dict[str, Any]]]:
    """Lê um arquivo JSON e extrai os registros com números de linha virtuais.

    Args:
        caminho_arquivo: Caminho do arquivo JSON no sistema de arquivos.

    Returns:
        Lista de tuplas contendo o índice do registro e o dicionário de campos.

    Raises:
        ValueError: Se o arquivo não existir, não for JSON válido ou não for lista.
    """
    if not os.path.exists(caminho_arquivo):
        raise ValueError(f"Arquivo não encontrado: {caminho_arquivo}")

    try:
        with open(caminho_arquivo, mode="r", encoding="utf-8") as arquivo:
            conteudo = json.load(arquivo)
    except Exception as erro:
        raise ValueError(f"Erro ao analisar arquivo JSON: {erro}")

    lista_itens: list[Any] = []
    if isinstance(conteudo, list):
        lista_itens = conteudo
    elif isinstance(conteudo, dict):
        if "itens" in conteudo and isinstance(conteudo["itens"], list):
            lista_itens = conteudo["itens"]
        elif "items" in conteudo and isinstance(conteudo["items"], list):
            lista_itens = conteudo["items"]
        else:
            raise ValueError(
                "JSON deve ser uma lista ou conter a chave 'itens'/'items' com lista."
            )
    else:
        raise ValueError("Estrutura do JSON inválida para processamento em lote.")

    registros: list[tuple[int, dict[str, Any]]] = []
    for indice, item in enumerate(lista_itens, start=1):
        if isinstance(item, dict):
            registros.append((indice, item))
        else:
            registros.append((indice, {"_invalido": item}))

    return registros


def validar_item_lote(
    num_linha: int,
    dados: dict[str, Any],
) -> tuple[Optional[BatchItem], Optional[str]]:
    """Valida a presença e consistência dos campos obrigatórios em um registro.

    Args:
        num_linha: Número identificador da linha.
        dados: Dicionário contendo os campos do registro.

    Returns:
        Tupla (BatchItem válido, None) se consistente, ou (None, mensagem_erro) se inválido.
    """
    if "_invalido" in dados:
        return None, "Item do lote não é um objeto/dicionário válido."

    moeda_origem_bruta = dados.get("moeda_origem") or dados.get("from")
    moeda_destino_bruta = dados.get("moeda_destino") or dados.get("to")
    valor_bruto = dados.get("valor") or dados.get("amount")

    if moeda_origem_bruta is None or str(moeda_origem_bruta).strip() == "":
        return None, "Campo obrigatório 'moeda_origem' ausente ou vazio."

    if moeda_destino_bruta is None or str(moeda_destino_bruta).strip() == "":
        return None, "Campo obrigatório 'moeda_destino' ausente ou vazio."

    if valor_bruto is None or str(valor_bruto).strip() == "":
        return None, "Campo obrigatório 'valor' ausente ou vazio."

    try:
        valor_float = float(valor_bruto)
    except (ValueError, TypeError):
        return None, f"Valor '{valor_bruto}' não é um número válido."

    if valor_float < 0:
        return None, f"Valor '{valor_float}' não pode ser negativo."

    item = BatchItem(
        linha=num_linha,
        moeda_origem=str(moeda_origem_bruta).strip(),
        moeda_destino=str(moeda_destino_bruta).strip(),
        valor=valor_float,
    )
    return item, None


def processar_lote_registros(
    registros: list[tuple[int, dict[str, Any]]],
    crypto_service: Optional[CryptoService] = None,
    usar_api_dinamica: bool = False,
) -> BatchReport:
    """Executa o processamento em lote com isolamento estrito de falhas por linha.

    Args:
        registros: Lista de tuplas (linha, dados_registro).
        crypto_service: Serviço opcional de consulta de criptomoedas.
        usar_api_dinamica: Se True, busca taxas em tempo real na API externa.

    Returns:
        BatchReport com o consolidado de todos os resultados.
    """
    relatorio = BatchReport(total_linhas=len(registros))
    servico = crypto_service or obter_crypto_service()

    for num_linha, dados in registros:
        item, erro_validacao = validar_item_lote(num_linha, dados)

        if erro_validacao is not None or item is None:
            moeda_origem_str = str(dados.get("moeda_origem", "DESCONHECIDO"))
            moeda_destino_str = str(dados.get("moeda_destino", "DESCONHECIDO"))
            valor_origem_float = 0.0
            try:
                if "valor" in dados:
                    valor_origem_float = float(dados["valor"])
            except Exception:
                valor_origem_float = 0.0

            relatorio.total_falhas += 1
            relatorio.itens.append(
                BatchResultItem(
                    linha=num_linha,
                    status="ERRO",
                    moeda_origem=moeda_origem_str,
                    moeda_destino=moeda_destino_str,
                    valor_origem=valor_origem_float,
                    valor_destino=None,
                    mensagem_erro=erro_validacao,
                )
            )
            continue

        try:
            taxa = obter_taxa_conversao(
                item.moeda_origem,
                item.moeda_destino,
                crypto_service=servico,
                usar_api_dinamica=usar_api_dinamica,
            )
            resultado = converter_moeda(item.valor, taxa)
            relatorio.total_sucesso += 1
            relatorio.itens.append(
                BatchResultItem(
                    linha=item.linha,
                    status="SUCESSO",
                    moeda_origem=item.moeda_origem,
                    moeda_destino=item.moeda_destino,
                    valor_origem=item.valor,
                    valor_destino=resultado,
                    mensagem_erro=None,
                )
            )
        except Exception as erro_proc:
            relatorio.total_falhas += 1
            relatorio.itens.append(
                BatchResultItem(
                    linha=item.linha,
                    status="ERRO",
                    moeda_origem=item.moeda_origem,
                    moeda_destino=item.moeda_destino,
                    valor_origem=item.valor,
                    valor_destino=None,
                    mensagem_erro=str(erro_proc),
                )
            )

    return relatorio


def processar_arquivo(
    caminho_arquivo: str,
    crypto_service: Optional[CryptoService] = None,
    usar_api_dinamica: bool = False,
) -> BatchReport:
    """Lê e processa um arquivo em formato CSV ou JSON.

    Args:
        caminho_arquivo: Caminho para o arquivo CSV ou JSON.
        crypto_service: Serviço de criptomoedas opcional.
        usar_api_dinamica: Se True, busca taxas em tempo real na API externa.

    Returns:
        Objeto BatchReport consolidado.

    Raises:
        ValueError: Se o formato do arquivo não for suportado ou a leitura falhar.
    """
    extensao = os.path.splitext(caminho_arquivo)[1].lower()

    if extensao == ".csv":
        registros = ler_arquivo_csv(caminho_arquivo)
    elif extensao == ".json":
        registros = ler_arquivo_json(caminho_arquivo)
    else:
        raise ValueError(
            f"Extensão '{extensao}' não suportada. Utilize arquivos .csv ou .json."
        )

    return processar_lote_registros(
        registros,
        crypto_service=crypto_service,
        usar_api_dinamica=usar_api_dinamica,
    )
