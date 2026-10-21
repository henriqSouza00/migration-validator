"""Lê as duas bases e roda as verificações configuradas."""

from sqlalchemy import create_engine, text

from migration_validator import checks
from migration_validator.config import Config


def _ler(engine, sql: str) -> list[dict]:
    with engine.connect() as conexao:
        return [dict(linha) for linha in conexao.execute(text(sql)).mappings()]


def executar(config: Config) -> list[checks.Resultado]:
    origem = create_engine(config.origem)
    destino = create_engine(config.destino)
    tol = config.tolerancia_valor
    resultados: list[checks.Resultado] = []

    for comp in config.comparacoes:
        linhas_o = _ler(origem, comp.origem_sql)
        linhas_d = _ler(destino, comp.destino_sql)
        idx_o = checks.indexar(linhas_o, comp.chave)
        idx_d = checks.indexar(linhas_d, comp.chave)

        resultados.append(checks.contagem(comp.nome, linhas_o, linhas_d))
        resultados.append(checks.chave_duplicada(comp.nome, "na origem", idx_o, comp.chave))
        resultados.append(checks.chave_duplicada(comp.nome, "no destino", idx_d, comp.chave))
        resultados.append(checks.faltando(comp.nome, idx_o, idx_d, comp.chave))
        resultados.append(checks.sobrando(comp.nome, idx_o, idx_d, comp.chave))
        if comp.comparar:
            resultados.append(
                checks.divergencias(comp.nome, idx_o, idx_d, comp.chave, comp.comparar, tol)
            )
        resultados.extend(checks.somas(comp.nome, linhas_o, linhas_d, comp.somar, tol))

    for r in config.regras_destino:
        resultados.append(checks.regra(r.nome, _ler(destino, r.sql)))

    return resultados
