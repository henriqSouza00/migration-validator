"""Testes: as bases de exemplo têm defeitos conhecidos; o validador precisa achar todos."""

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "samples"))

import gerar_bases  # noqa: E402
from migration_validator import checks, config, runner  # noqa: E402

DEF = gerar_bases.DEFEITOS


@pytest.fixture(scope="module")
def resultados(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("bases")
    origem, destino = gerar_bases.gerar(pasta)
    cfg = config.carregar(RAIZ / "config" / "exemplo_escola.yaml")
    cfg.origem = f"sqlite:///{origem.as_posix()}"
    cfg.destino = f"sqlite:///{destino.as_posix()}"
    return {(r.comparacao, r.verificacao): r for r in runner.executar(cfg)}


def test_alunos(resultados):
    assert resultados["Alunos", "Faltando no destino"].total_problemas == DEF["alunos_faltando"]
    assert resultados["Alunos", "Chave repetida no destino"].total_problemas == DEF["alunos_chave_repetida"]
    assert resultados["Alunos", "Sobrando no destino"].total_problemas == DEF["alunos_sobrando"]
    assert resultados["Alunos", "Chave repetida na origem"].ok


def test_alunos_divergencias(resultados):
    r = resultados["Alunos", "Valores diferentes"]
    por_coluna = {}
    for linha in r.exemplos:
        por_coluna[linha["coluna"]] = por_coluna.get(linha["coluna"], 0) + 1
    assert por_coluna == DEF["alunos_divergencias"]


def test_parcelas(resultados):
    assert resultados["Parcelas", "Faltando no destino"].total_problemas == DEF["parcelas_faltando"]
    assert resultados["Parcelas", "Sobrando no destino"].ok
    assert not resultados["Parcelas", "Soma de valor"].ok


def test_parcelas_divergencias(resultados):
    r = resultados["Parcelas", "Valores diferentes"]
    assert r.total_problemas == sum(DEF["parcelas_divergencias"].values())


def test_regras(resultados):
    assert resultados["Regras do destino", "Parcela apontando para pessoa que não existe"].total_problemas == DEF["parcelas_orfas"]
    assert resultados["Regras do destino", "Mesmo CPF em pessoas diferentes"].total_problemas == DEF["cpf_repetido"]
    assert resultados["Regras do destino", "Parcela com valor zerado ou negativo"].ok


@pytest.mark.parametrize("a, b, esperado", [
    ("01234567890", "1234567890", False),   # CPF é texto: zero à esquerda importa
    (150.0, "150.00", True),                # número × texto numérico
    (150.0, 150.011, False),
    (150.0, 150.01, True),                  # dentro da tolerância
    ("  ANA ", "ANA", True),                # espaço nas pontas não conta
    ("", None, True),                       # vazio = nulo
    ("ANA  LIMA", "ANA LIMA", False),       # espaço no meio conta
])
def test_iguais(a, b, esperado):
    assert checks.iguais(a, b, 0.01) is esperado
