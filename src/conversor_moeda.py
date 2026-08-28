"""Funções para conversão de moedas."""

TAXAS_PARA_REAL: dict[str, float] = {
    "real": 1.0,
    "dolar": 5.25,
    "dólar": 5.25,
    "euro": 5.70,
}


def obter_taxa_conversao(moeda_origem: str, moeda_destino: str) -> float:
    """Obtém a taxa de conversão entre moedas pelo nome.

    Args:
        moeda_origem: Nome da moeda de origem.
        moeda_destino: Nome da moeda de destino.

    Returns:
        A quantidade da moeda de destino para cada unidade de origem.

    Raises:
        ValueError: Se alguma moeda não estiver disponível.
    """
    origem = moeda_origem.strip().lower()
    destino = moeda_destino.strip().lower()

    if origem not in TAXAS_PARA_REAL or destino not in TAXAS_PARA_REAL:
        raise ValueError("Moeda não disponível para conversão.")

    return TAXAS_PARA_REAL[origem] / TAXAS_PARA_REAL[destino]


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
