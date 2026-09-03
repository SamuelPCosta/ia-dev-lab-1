"""Serviço de cotação de criptomoedas com suporte a resiliência e fallback."""

import json
import urllib.error
import urllib.request
from typing import Optional

from src.models import CryptoQuote

MAPEAMENTO_CRIPTO: dict[str, str] = {
    "bitcoin": "BTC",
    "btc": "BTC",
    "ethereum": "ETH",
    "eth": "ETH",
}

MAPEAMENTO_FIAT: dict[str, str] = {
    "real": "BRL",
    "brl": "BRL",
    "dolar": "USD",
    "dólar": "USD",
    "usd": "USD",
    "euro": "EUR",
    "eur": "EUR",
}


class CryptoService:
    """Cliente para consulta de cotações de criptomoedas com fallback."""

    def __init__(
        self,
        timeout: float = 3.0,
        primary_base_url: Optional[str] = None,
        secondary_base_url: Optional[str] = None,
    ) -> None:
        """Inicializa o serviço de criptomoedas.

        Args:
            timeout: Tempo limite em segundos para as requisições HTTP.
            primary_base_url: URL base personalizada para a API primária.
            secondary_base_url: URL base personalizada para a API secundária.
        """
        self.timeout: float = timeout
        self.primary_base_url: str = (
            primary_base_url
            or "https://economia.awesomeapi.com.br/last"
        )
        self.secondary_base_url: str = (
            secondary_base_url
            or "https://api.coinbase.com/v2/prices"
        )

    def normalizar_simbolo_cripto(self, cripto: str) -> str:
        """Normaliza o identificador da criptomoeda para código padrão.

        Args:
            cripto: Nome ou código da criptomoeda.

        Returns:
            Código em maiúsculo (ex: BTC).

        Raises:
            ValueError: Se a criptomoeda não for reconhecida.
        """
        chave = cripto.strip().lower()
        if chave not in MAPEAMENTO_CRIPTO:
            raise ValueError(f"Criptomoeda '{cripto}' não suportada.")
        return MAPEAMENTO_CRIPTO[chave]

    def normalizar_moeda_fiat(self, fiat: str) -> str:
        """Normaliza o identificador da moeda fiduciária para código padrão.

        Args:
            fiat: Nome ou código da moeda fiduciária.

        Returns:
            Código em maiúsculo (ex: BRL, USD).

        Raises:
            ValueError: Se a moeda fiduciária não for reconhecida.
        """
        chave = fiat.strip().lower()
        if chave not in MAPEAMENTO_FIAT:
            raise ValueError(f"Moeda fiduciária '{fiat}' não suportada.")
        return MAPEAMENTO_FIAT[chave]

    def consultar_api_primaria(
        self,
        cripto: str,
        moeda_fiat: str,
    ) -> CryptoQuote:
        """Consulta a cotação na API primária.

        Args:
            cripto: Código ou nome da criptomoeda.
            moeda_fiat: Código ou nome da moeda fiduciária.

        Returns:
            Objeto CryptoQuote com o valor e a fonte primária.

        Raises:
            ValueError: Se a resposta for inválida ou o preço for nulo/negativo.
            Exception: Em caso de falha de conexão, timeout ou erro HTTP.
        """
        simbolo_cripto = self.normalizar_simbolo_cripto(cripto)
        simbolo_fiat = self.normalizar_moeda_fiat(moeda_fiat)
        par = f"{simbolo_cripto}-{simbolo_fiat}"
        par_chave = f"{simbolo_cripto}{simbolo_fiat}"
        url = f"{self.primary_base_url}/{par}"

        req = urllib.request.Request(
            url,
            headers={"User-Agent": "ConversorMoedas/1.0"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as response:
            status_code = getattr(response, "status", 200)
            if status_code >= 400:
                raise ValueError(f"Erro HTTP {status_code} na API primária.")
            dados = json.loads(response.read().decode("utf-8"))

        if par_chave not in dados or "bid" not in dados[par_chave]:
            raise ValueError("Formato de resposta inesperado na API primária.")

        preco = float(dados[par_chave]["bid"])
        if preco <= 0:
            raise ValueError("Preço retornado pela API primária é inválido.")

        return CryptoQuote(
            cripto=simbolo_cripto,
            moeda_fiat=simbolo_fiat,
            preco=preco,
            origem="API_PRIMARIA",
        )

    def consultar_api_secundaria(
        self,
        cripto: str,
        moeda_fiat: str,
    ) -> CryptoQuote:
        """Consulta a cotação na API secundária como fallback.

        Args:
            cripto: Código ou nome da criptomoeda.
            moeda_fiat: Código ou nome da moeda fiduciária.

        Returns:
            Objeto CryptoQuote com o valor e a fonte secundária.

        Raises:
            ValueError: Se a resposta for inválida ou o preço for nulo/negativo.
            Exception: Em caso de falha de conexão, timeout ou erro HTTP.
        """
        simbolo_cripto = self.normalizar_simbolo_cripto(cripto)
        simbolo_fiat = self.normalizar_moeda_fiat(moeda_fiat)
        url = f"{self.secondary_base_url}/{simbolo_cripto}-{simbolo_fiat}/spot"

        req = urllib.request.Request(
            url,
            headers={"User-Agent": "ConversorMoedas/1.0"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as response:
            status_code = getattr(response, "status", 200)
            if status_code >= 400:
                raise ValueError(f"Erro HTTP {status_code} na API secundária.")
            dados = json.loads(response.read().decode("utf-8"))

        if "data" not in dados or "amount" not in dados["data"]:
            raise ValueError("Formato de resposta inesperado na API secundária.")

        preco = float(dados["data"]["amount"])
        if preco <= 0:
            raise ValueError("Preço retornado pela API secundária é inválido.")

        return CryptoQuote(
            cripto=simbolo_cripto,
            moeda_fiat=simbolo_fiat,
            preco=preco,
            origem="API_SECUNDARIA",
        )

    def obter_cotacao(
        self,
        cripto: str,
        moeda_fiat: str = "BRL",
    ) -> CryptoQuote:
        """Obtém a cotação de uma criptomoeda acionando fallback em caso de falha.

        Args:
            cripto: Nome ou código da criptomoeda.
            moeda_fiat: Moeda fiduciária para conversão.

        Returns:
            Objeto CryptoQuote com a cotação obtida.

        Raises:
            ValueError: Se ambas as APIs falharem ou moedas forem inválidas.
        """
        try:
            return self.consultar_api_primaria(cripto, moeda_fiat)
        except Exception:
            try:
                return self.consultar_api_secundaria(cripto, moeda_fiat)
            except Exception as erro_secundaria:
                raise ValueError(
                    f"Falha ao obter cotação de {cripto} nas APIs primária e secundária: {erro_secundaria}"
                )


_instancia_crypto_service: Optional[CryptoService] = None


def obter_crypto_service() -> CryptoService:
    """Retorna ou inicializa a instância padrão de CryptoService.

    Returns:
        Instância de CryptoService.
    """
    global _instancia_crypto_service
    if _instancia_crypto_service is None:
        _instancia_crypto_service = CryptoService()
    return _instancia_crypto_service
