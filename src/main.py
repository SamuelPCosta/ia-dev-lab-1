"""Ponto de entrada da aplicação de conversão de moedas."""

from conversor_moeda import converter_moeda, obter_taxa_conversao

MOEDAS_DISPONIVEIS: dict[str, str] = {
    "1": "dólar",
    "2": "euro",
}


def exibir_menu() -> None:
    """Exibe as opções de moedas disponíveis para conversão."""
    print("Conversor de moedas")
    print("1 - Dólar")
    print("2 - Euro")


def obter_moeda_desejada(opcao: str) -> str:
    """Retorna a moeda associada à opção selecionada.

    Args:
        opcao: Número escolhido pelo usuário no menu.

    Returns:
        O nome da moeda de destino.

    Raises:
        ValueError: Se a opção não estiver disponível.
    """
    if opcao not in MOEDAS_DISPONIVEIS:
        raise ValueError("Opção de moeda inválida.")

    return MOEDAS_DISPONIVEIS[opcao]


def main() -> None:
    """Converte um valor em reais para a moeda escolhida no menu."""
    try:
        exibir_menu()
        opcao = input("Escolha a moeda desejada: ").strip()
        moeda_destino = obter_moeda_desejada(opcao)
        valor = float(input("Digite o valor em BRL: "))
        taxa_conversao = obter_taxa_conversao("real", moeda_destino)
        resultado = converter_moeda(valor, taxa_conversao)
        print(f"Resultado: {resultado:.2f} {moeda_destino.upper()}")
    except ValueError as erro:
        print(f"Erro: {erro}")


if __name__ == "__main__":
    main()
