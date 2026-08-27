from src.conversor_moeda import converter_moeda


def main() -> None:
    """Solicita um valor e uma taxa, exibindo a conversão."""
    valor = float(input("Digite o valor a converter: "))
    taxa_conversao = float(input("Digite a taxa de conversão: "))
    resultado = converter_moeda(valor, taxa_conversao)
    print(f"Valor convertido: {resultado:.2f}")


if __name__ == "__main__":
    main()