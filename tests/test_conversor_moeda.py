"""Testes do conversor de moedas."""

import pytest

from src.conversor_moeda import converter_moeda, obter_taxa_conversao


def test_converte_moeda_a() -> None:
    """Verifica a conversão de um valor monetário."""
    assert converter_moeda(10.0, 5.25) == 52.5


def test_rejeita_taxa_zero_b() -> None:
    """Verifica que uma taxa zero não é aceita."""
    with pytest.raises(ValueError):
        converter_moeda(10.0, 0.0)


def test_obtem_taxa_por_nome_c() -> None:
    """Verifica a obtenção da taxa entre moedas conhecidas."""
    assert obter_taxa_conversao("dólar", "real") == 5.25
