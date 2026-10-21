"""Relatório em Markdown (abre bonito no GitHub e em qualquer editor)."""

from datetime import datetime

from migration_validator.checks import Resultado


def _celula(valor) -> str:
    if valor is None:
        return "*(vazio)*"
    return str(valor).replace("|", "\\|").replace("\n", " ")


def _tabela(linhas: list[dict]) -> list[str]:
    colunas = list(linhas[0].keys())
    saida = ["| " + " | ".join(colunas) + " |", "|" + "---|" * len(colunas)]
    for linha in linhas:
        saida.append("| " + " | ".join(_celula(linha.get(c)) for c in colunas) + " |")
    return saida


def markdown(resultados: list[Resultado], titulo: str) -> str:
    falhas = [r for r in resultados if not r.ok]
    linhas = [
        f"# {titulo}",
        "",
        f"Gerado em {datetime.now():%d/%m/%Y %H:%M}  ",
        f"**{len(resultados) - len(falhas)} de {len(resultados)} verificações OK** · "
        f"{len(falhas)} com problema",
        "",
        "## Resumo",
        "",
        "| Comparação | Verificação | Status | Resultado |",
        "|---|---|---|---|",
    ]
    for r in resultados:
        status = "✅ OK" if r.ok else "❌ FALHA"
        linhas.append(f"| {r.comparacao} | {r.verificacao} | {status} | {_celula(r.resumo)} |")

    if falhas:
        linhas += ["", "## Detalhes dos problemas"]
        for r in falhas:
            linhas += ["", f"### {r.comparacao} — {r.verificacao}", "", r.resumo]
            if r.exemplos:
                mostrando = len(r.exemplos)
                if r.total_problemas > mostrando:
                    linhas += ["", f"*Mostrando {mostrando} de {r.total_problemas}.*"]
                linhas += [""] + _tabela(r.exemplos)

    return "\n".join(linhas) + "\n"
