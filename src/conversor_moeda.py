"""Funções para conversão de moedas fiduciárias e criptomoedas com taxas dinâmicas."""

import json
import urllib.error
import urllib.request
from typing import Optional

try:
    from src.crypto_service import (
        MAPEAMENTO_CRIPTO,
        CryptoService,
        obter_crypto_service,
    )
except ImportError:
    from crypto_service import (
        MAPEAMENTO_CRIPTO,
        CryptoService,
        obter_crypto_service,
    )

TAXAS_PADRAO_REAL: dict[str, float] = {
    "real": 1.0,
    "brl": 1.0,
    "dolar": 5.25,
    "dólar": 5.25,
    "usd": 5.25,
    "euro": 5.70,
    "eur": 5.70,
}

MAPEAMENTO_FIAT_API: dict[str, str] = {
    "dolar": "USD",
    "dólar": "USD",
    "usd": "USD",
    "euro": "EUR",
    "eur": "EUR",
}


def obter_taxa_dinamica_api(
    moeda: str,
    timeout: float = 3.0,
    url_base: str = "https://economia.awesomeapi.com.br/last",
) -> Optional[float]:
    """Consulta taxa de conversão em tempo real de uma moeda fiduciária para BRL.

    Args:
        moeda: Nome ou código da moeda fiduciária.
        timeout: Tempo limite da requisição em segundos.
        url_base: URL base do serviço de cotações.

    Returns:
        Valor unitário da moeda em Reais (BRL), ou None em caso de falha.
    """
    chave = moeda.strip().lower()
    if chave in ("real", "brl"):
        return 1.0

    if chave not in MAPEAMENTO_FIAT_API:
        return None

    simbolo = MAPEAMENTO_FIAT_API[chave]
    par = f"{simbolo}-BRL"
    par_chave = f"{simbolo}BRL"
    url = f"{url_base}/{par}"

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "ConversorMoedas/1.0"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status_code = getattr(response, "status", 200)
            if status_code >= 400:
                return None
            dados = json.loads(response.read().decode("utf-8"))

        if par_chave in dados and "bid" in dados[par_chave]:
            preco = float(dados[par_chave]["bid"])
            if preco > 0:
                return preco
    except Exception:
        return None

    return None


def obter_cotacao_para_real(
    moeda: str,
    crypto_service: Optional[CryptoService] = None,
    usar_api_dinamica: bool = True,
) -> float:
    """Obtém o valor unitário de uma moeda em Reais (BRL).

    Args:
        moeda: Nome ou símbolo da moeda.
        crypto_service: Serviço de criptomoedas opcional.
        usar_api_dinamica: Indica se deve consultar a API externa em tempo real.

    Returns:
        Valor da moeda em Reais (BRL).

    Raises:
        ValueError: Se a moeda for inválida ou não puder ser cotada.
    """
    chave = moeda.strip().lower()
    servico = crypto_service or obter_crypto_service()

    if chave in ("real", "brl"):
        return 1.0

    eh_cripto = chave in MAPEAMENTO_CRIPTO

    if eh_cripto:
        cotacao_cripto = servico.obter_cotacao(chave, "BRL")
        return cotacao_cripto.preco

    if usar_api_dinamica:
        taxa_dinamica = obter_taxa_dinamica_api(chave)
        if taxa_dinamica is not None and taxa_dinamica > 0:
            return taxa_dinamica

    if chave in TAXAS_PADRAO_REAL:
        return TAXAS_PADRAO_REAL[chave]

    raise ValueError(f"Moeda '{moeda}' não disponível para conversão.")


def obter_taxa_conversao(
    moeda_origem: str,
    moeda_destino: str,
    crypto_service: Optional[CryptoService] = None,
    usar_api_dinamica: bool = True,
) -> float:
    """Obtém a taxa de conversão entre moedas estáticas ou criptomoedas.

    Args:
        moeda_origem: Nome ou símbolo da moeda de origem.
        moeda_destino: Nome ou símbolo da moeda de destino.
        crypto_service: Serviço para cotação de criptomoedas opcional.
        usar_api_dinamica: Se True, busca taxas dinamicamente na API externa.

    Returns:
        A quantidade da moeda de destino para cada unidade de origem.

    Raises:
        ValueError: Se alguma moeda for desconhecida, a cotação falhar
            ou ocorrer divisão por zero.
    """
    origem = moeda_origem.strip().lower()
    destino = moeda_destino.strip().lower()

    valor_base_origem = obter_cotacao_para_real(
        origem,
        crypto_service=crypto_service,
        usar_api_dinamica=usar_api_dinamica,
    )
    valor_base_destino = obter_cotacao_para_real(
        destino,
        crypto_service=crypto_service,
        usar_api_dinamica=usar_api_dinamica,
    )

    if valor_base_destino == 0:
        raise ValueError("Divisão por zero não permitida no cálculo da taxa.")

    taxa = valor_base_origem / valor_base_destino

    if taxa <= 0:
        raise ValueError("A taxa calculada deve ser estritamente positiva.")

    return taxa


def converter_moeda(valor: float, taxa_conversao: float) -> float:
    """Converte um valor monetário usando uma taxa de conversão.

    Args:
        valor: Quantia na moeda de origem.
        taxa_conversao: Quantidade de moeda de destino para cada unidade de origem.

    Returns:
        O valor equivalente na moeda de destino.

    Raises:
        ValueError: Se a taxa de conversão for menor ou igual a zero.
    """
    if taxa_conversao <= 0:
        raise ValueError("A taxa de conversão deve ser maior que zero.")

    return valor * taxa_conversao
