"""Gerador e exportador de relatórios para processamento em lote."""

try:
    from src.crypto_service import MAPEAMENTO_CRIPTO
    from src.models import BatchReport
except ImportError:
    from crypto_service import MAPEAMENTO_CRIPTO
    from models import BatchReport


def gerar_relatorio_texto(relatorio: BatchReport) -> str:
    """Gera a representação textual consolidada do relatório de lote.

    Args:
        relatorio: Objeto BatchReport contendo estatísticas e itens.

    Returns:
        String formatada com o resumo e detalhes do processamento.
    """
    taxa_sucesso = 0.0
    if relatorio.total_linhas > 0:
        taxa_sucesso = (relatorio.total_sucesso / relatorio.total_linhas) * 100.0

    linhas: list[str] = [
        "=" * 60,
        "              RELATÓRIO DE PROCESSAMENTO EM LOTE            ",
        "=" * 60,
        f"Total de registros: {relatorio.total_linhas}",
        f"Sucessos: {relatorio.total_sucesso}",
        f"Falhas: {relatorio.total_falhas}",
        f"Taxa de sucesso: {taxa_sucesso:.1f}%",
        "-" * 60,
        "DETALHAMENTO DOS REGISTROS:",
        "-" * 60,
    ]

    for item in relatorio.itens:
        if item.status == "SUCESSO":
            eh_cripto = item.moeda_destino.strip().lower() in MAPEAMENTO_CRIPTO
            if item.valor_destino is not None:
                if eh_cripto:
                    resultado_formatado = f"{item.valor_destino:.8f}"
                else:
                    resultado_formatado = f"{item.valor_destino:.2f}"
            else:
                resultado_formatado = "N/D"

            linhas.append(
                f"[LINHA {item.linha:02d}] [SUCESSO] {item.valor_origem:.2f} "
                f"{item.moeda_origem.upper()} -> {item.moeda_destino.upper()} = "
                f"{resultado_formatado} {item.moeda_destino.upper()}"
            )
        else:
            linhas.append(
                f"[LINHA {item.linha:02d}] [ERRO] {item.valor_origem:.2f} "
                f"{item.moeda_origem.upper()} -> {item.moeda_destino.upper()} | "
                f"Mensagem: {item.mensagem_erro}"
            )

    linhas.append("=" * 60)
    return "\n".join(linhas)


def salvar_relatorio_arquivo(relatorio: BatchReport, caminho_arquivo: str) -> None:
    """Salva o relatório textual em um arquivo em disco.

    Args:
        relatorio: Objeto BatchReport a ser exportado.
        caminho_arquivo: Caminho de destino para gravação do arquivo.
    """
    conteudo = gerar_relatorio_texto(relatorio)
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(conteudo)
