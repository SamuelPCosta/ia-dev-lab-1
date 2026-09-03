"""Modelos de dados para o sistema de conversão."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BatchItem:
    """Representa um item de entrada para processamento em lote.

    Attributes:
        linha: Número da linha no arquivo de entrada.
        moeda_origem: Moeda de origem da conversão.
        moeda_destino: Moeda de destino da conversão.
        valor: Valor numérico a ser convertido.
    """

    linha: int
    moeda_origem: str
    moeda_destino: str
    valor: float


@dataclass
class BatchResultItem:
    """Representa o resultado individual do processamento de uma linha.

    Attributes:
        linha: Número da linha processada.
        status: Status da conversão ('SUCESSO' ou 'ERRO').
        moeda_origem: Moeda de origem.
        moeda_destino: Moeda de destino.
        valor_origem: Valor original fornecido.
        valor_destino: Valor convertido ou None em caso de falha.
        mensagem_erro: Descrição do erro em caso de falha.
    """

    linha: int
    status: str
    moeda_origem: str
    moeda_destino: str
    valor_origem: float
    valor_destino: Optional[float] = None
    mensagem_erro: Optional[str] = None


@dataclass
class BatchReport:
    """Representa o relatório consolidado de processamento em lote.

    Attributes:
        total_linhas: Quantidade total de registros processados.
        total_sucesso: Quantidade de conversões com sucesso.
        total_falhas: Quantidade de conversões que falharam.
        itens: Lista detalhada com o resultado de cada registro.
    """

    total_linhas: int = 0
    total_sucesso: int = 0
    total_falhas: int = 0
    itens: list[BatchResultItem] = field(default_factory=list)


@dataclass
class CryptoQuote:
    """Representa a cotação obtida de uma criptomoeda.

    Attributes:
        cripto: Símbolo ou nome da criptomoeda.
        moeda_fiat: Moeda fiduciária de referência.
        preco: Valor unitário da criptomoeda na moeda de referência.
        origem: Identificação da fonte da cotação.
    """

    cripto: str
    moeda_fiat: str
    preco: float
    origem: str
