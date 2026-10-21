"""Linha de comando: python -m migration_validator config.yaml"""

import argparse
import sys
from pathlib import Path

from migration_validator import config, report, runner


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="migration_validator",
        description="Compara a base de origem com a de destino e gera um relatório.",
    )
    parser.add_argument("config", help="arquivo YAML com as comparações")
    parser.add_argument(
        "--saida", default="reports/relatorio.md", help="onde salvar o relatório (Markdown)"
    )
    parser.add_argument("--titulo", default="Relatório de validação da migração")
    args = parser.parse_args(argv)
    # Terminal do Windows usa cp1252 e estraga os acentos
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    resultados = runner.executar(config.carregar(args.config))

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(report.markdown(resultados, args.titulo), encoding="utf-8")

    for r in resultados:
        status = "OK   " if r.ok else "FALHA"
        print(f"[{status}] {r.comparacao} · {r.verificacao}: {r.resumo}")

    falhas = sum(not r.ok for r in resultados)
    print(f"\n{len(resultados) - falhas}/{len(resultados)} OK · relatório em {saida}")
    # Código de saída 1 quando há problema: dá para usar em CI ou num .bat
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
