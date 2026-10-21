"""Verificações entre origem e destino.

Cada função recebe linhas já lidas (listas de dicionários) e devolve um
`Resultado`. Não há acesso a banco aqui, o que facilita testar.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

MAX_EXEMPLOS = 10
# Folga para o erro de ponto flutuante (150.01 - 150.0 dá 0.0100000000000051)
EPSILON = 1e-9

Linha = dict
Indice = dict[tuple, list[Linha]]


@dataclass
class Resultado:
    comparacao: str
    verificacao: str
    ok: bool
    resumo: str
    total_problemas: int = 0
    exemplos: list[Linha] = field(default_factory=list)


# ---------------------------------------------------------------- normalização

def _normalizar(valor):
    """Deixa origem e destino no mesmo formato antes de comparar."""
    if valor is None:
        return None
    if isinstance(valor, str):
        valor = valor.strip()
        return valor or None
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    return valor


def _numero(valor):
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float, Decimal)):
        return float(valor)
    return None


def _como_numero(valor):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def iguais(a, b, tolerancia: float) -> bool:
    a, b = _normalizar(a), _normalizar(b)
    if a is None or b is None:
        return a is None and b is None
    # Só compara como número se pelo menos um lado já é número.
    # Assim CPF "012..." (texto) não vira 12 e perde o zero.
    if _numero(a) is not None or _numero(b) is not None:
        na, nb = _como_numero(a), _como_numero(b)
        if na is not None and nb is not None:
            return abs(na - nb) <= tolerancia + EPSILON
    return str(a) == str(b)


def indexar(linhas: list[Linha], chave: list[str]) -> Indice:
    indice: Indice = defaultdict(list)
    for linha in linhas:
        indice[tuple(_normalizar(linha[c]) for c in chave)].append(linha)
    return indice


def _br(valor: float, sinal: bool = False) -> str:
    """1234.5 -> '1.234,50' (formato brasileiro)."""
    texto = f"{valor:+,.2f}" if sinal else f"{valor:,.2f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def _qt(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def _chave_dict(chave: list[str], valores: tuple) -> Linha:
    return dict(zip(chave, valores))


# ---------------------------------------------------------------- verificações

def contagem(nome: str, origem: list[Linha], destino: list[Linha]) -> Resultado:
    qo, qd = len(origem), len(destino)
    return Resultado(
        nome, "Contagem de linhas", qo == qd,
        f"origem {qo} × destino {qd} (diferença {qd - qo:+d})",
        total_problemas=abs(qd - qo),
    )


def chave_duplicada(nome: str, lado: str, indice: Indice, chave: list[str]) -> Resultado:
    repetidas = [(k, v) for k, v in indice.items() if len(v) > 1]
    extras = sum(len(v) - 1 for _, v in repetidas)
    exemplos = [
        {**_chave_dict(chave, k), "vezes": len(v)} for k, v in repetidas[:MAX_EXEMPLOS]
    ]
    return Resultado(
        nome, f"Chave repetida {lado}", not repetidas,
        f"{_qt(len(repetidas), 'chave repetida', 'chaves repetidas')} ({_qt(extras, 'linha', 'linhas')} a mais)" if repetidas else "nenhuma",
        total_problemas=extras, exemplos=exemplos,
    )


def faltando(nome: str, origem: Indice, destino: Indice, chave: list[str]) -> Resultado:
    ausentes = [k for k in origem if k not in destino]
    return Resultado(
        nome, "Faltando no destino", not ausentes,
        f"{_qt(len(ausentes), 'registro da origem não chegou', 'registros da origem não chegaram')}" if ausentes else "nenhum",
        total_problemas=len(ausentes),
        exemplos=[origem[k][0] for k in ausentes[:MAX_EXEMPLOS]],
    )


def sobrando(nome: str, origem: Indice, destino: Indice, chave: list[str]) -> Resultado:
    extras = [k for k in destino if k not in origem]
    return Resultado(
        nome, "Sobrando no destino", not extras,
        f"{_qt(len(extras), 'registro no destino não existe', 'registros no destino não existem')} na origem" if extras else "nenhum",
        total_problemas=len(extras),
        exemplos=[destino[k][0] for k in extras[:MAX_EXEMPLOS]],
    )


def divergencias(
    nome: str, origem: Indice, destino: Indice, chave: list[str],
    colunas: list[str], tolerancia: float,
) -> Resultado:
    """Compara coluna a coluna os registros que existem dos dois lados."""
    problemas = []
    por_coluna: dict[str, int] = defaultdict(int)
    for k, linhas_o in origem.items():
        if k not in destino:
            continue
        o, d = linhas_o[0], destino[k][0]
        for coluna in colunas:
            if not iguais(o.get(coluna), d.get(coluna), tolerancia):
                por_coluna[coluna] += 1
                problemas.append({
                    **_chave_dict(chave, k), "coluna": coluna,
                    "origem": o.get(coluna), "destino": d.get(coluna),
                })

    resumo = ", ".join(f"{c}: {q}" for c, q in por_coluna.items()) or "nenhuma"
    return Resultado(
        nome, "Valores diferentes", not problemas, resumo,
        total_problemas=len(problemas), exemplos=problemas[:MAX_EXEMPLOS],
    )


def somas(
    nome: str, origem: list[Linha], destino: list[Linha],
    colunas: list[str], tolerancia: float,
) -> list[Resultado]:
    resultados = []
    for coluna in colunas:
        so = sum(_como_numero(l.get(coluna)) or 0 for l in origem)
        sd = sum(_como_numero(l.get(coluna)) or 0 for l in destino)
        ok = abs(so - sd) <= tolerancia + EPSILON
        resultados.append(Resultado(
            nome, f"Soma de {coluna}", ok,
            f"origem {_br(so)} × destino {_br(sd)} (diferença {_br(sd - so, sinal=True)})",
            total_problemas=0 if ok else 1,
        ))
    return resultados


def regra(nome: str, linhas: list[Linha]) -> Resultado:
    return Resultado(
        "Regras do destino", nome, not linhas,
        _qt(len(linhas), "linha", "linhas") if linhas else "nenhuma",
        total_problemas=len(linhas), exemplos=linhas[:MAX_EXEMPLOS],
    )
