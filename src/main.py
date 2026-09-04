"""Ponto de entrada da aplicação CLI de conversão de moedas e criptomoedas."""

import os
import sys
from typing import Optional

try:
    from src.batch_processor import processar_arquivo
    from src.conversor_moeda import converter_moeda, obter_taxa_conversao
    from src.report_generator import gerar_relatorio_texto, salvar_relatorio_arquivo
except ImportError:
    from batch_processor import processar_arquivo
    from conversor_moeda import converter_moeda, obter_taxa_conversao
    from report_generator import gerar_relatorio_texto, salvar_relatorio_arquivo


def exibir_menu_principal() -> None:
    """Exibe as opções do menu principal da CLI."""
    print("=" * 45)
    print("           CONVERSOR DE MOEDAS E CRIPTO      ")
    print("=" * 45)
    print("1 - Conversão Individual (Fiduciárias e Cripto)")
    print("2 - Processamento em Lote (.csv ou .json)")
    print("0 - Sair")
    print("=" * 45)


def formatar_resultado(valor: float, moeda_destino: str) -> str:
    """Formata o valor convertido considerando moedas com alta ou baixa precisão.

    Args:
        valor: Valor numérico convertido.
        moeda_destino: Nome ou código da moeda destino.

    Returns:
        String formatada do valor com unidade.
    """
    moeda = moeda_destino.strip().lower()
    if moeda in ("btc", "bitcoin", "eth", "ethereum"):
        return f"{valor:.8f} {moeda_destino.upper()}"
    return f"{valor:.2f} {moeda_destino.upper()}"


def executar_conversao_individual() -> None:
    """Executa o fluxo interativo de conversão individual de moedas."""
    moeda_origem = input("Digite a moeda de origem (ex: real, dolar, btc): ").strip()
    moeda_destino = input("Digite a moeda de destino (ex: real, dolar, btc): ").strip()
    valor_str = input("Digite o valor a ser convertido: ").strip()

    try:
        valor = float(valor_str)
    except ValueError:
        raise ValueError(f"Valor '{valor_str}' não é um número válido.")

    if valor < 0:
        raise ValueError("O valor não pode ser negativo.")

    taxa = obter_taxa_conversao(moeda_origem, moeda_destino, usar_api_dinamica=True)
    resultado = converter_moeda(valor, taxa)
    resultado_formatado = formatar_resultado(resultado, moeda_destino)
    print(f"\nResultado da Conversão: {resultado_formatado}")


def executar_processamento_lote() -> None:
    """Executa o fluxo interativo de processamento de arquivos em lote."""
    caminho_arquivo = input("Informe o caminho do arquivo (.csv ou .json): ").strip()
    relatorio = processar_arquivo(caminho_arquivo, usar_api_dinamica=True)
    relatorio_texto = gerar_relatorio_texto(relatorio)

    print("\n" + relatorio_texto)

    deseja_salvar = (
        input("\nDeseja salvar o relatório em um arquivo de texto? (s/n): ")
        .strip()
        .lower()
    )
    if deseja_salvar in ("s", "sim", "y", "yes"):
        caminho_destino = input("Informe o caminho de saída do relatório: ").strip()
        salvar_relatorio_arquivo(relatorio, caminho_destino)
        print(f"Relatório gravado com sucesso em: {caminho_destino}")


def main() -> None:
    """Controlador principal da interface de linha de comando."""
    exibir_menu_principal()
    opcao = input("Escolha uma opção: ").strip()

    try:
        if opcao == "1":
            executar_conversao_individual()
        elif opcao == "2":
            executar_processamento_lote()
        elif opcao in ("0", "sair", "exit"):
            print("Encerrando a aplicação.")
        else:
            raise ValueError(f"Opção '{opcao}' inválida.")
    except Exception as erro:
        print(f"\nErro: {erro}")


if __name__ == "__main__":
    main()
