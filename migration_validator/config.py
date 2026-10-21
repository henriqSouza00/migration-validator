"""Leitura do arquivo de configuração (YAML)."""

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class Comparacao:
    """Uma tabela (ou consulta) comparada entre origem e destino."""

    nome: str
    origem_sql: str
    destino_sql: str
    chave: list[str]
    comparar: list[str] = field(default_factory=list)
    somar: list[str] = field(default_factory=list)


@dataclass
class Regra:
    """Consulta no destino que precisa voltar vazia (órfãos, duplicados, nulos...)."""

    nome: str
    sql: str


@dataclass
class Config:
    origem: str
    destino: str
    tolerancia_valor: float
    comparacoes: list[Comparacao]
    regras_destino: list[Regra]


def _expandir(valor: str) -> str:
    """Troca ${VARIAVEL} pelo valor do ambiente, para a senha não ficar no arquivo."""
    expandido = os.path.expandvars(valor)
    if "${" in expandido:
        raise ValueError(f"Variável de ambiente não definida em: {valor}")
    return expandido


def carregar(caminho: str | Path) -> Config:
    with open(caminho, encoding="utf-8") as arquivo:
        bruto = yaml.safe_load(arquivo)

    comparacoes = []
    for item in bruto.get("comparacoes", []):
        chave = item["chave"]
        comparacoes.append(
            Comparacao(
                nome=item["nome"],
                origem_sql=item["origem_sql"],
                destino_sql=item["destino_sql"],
                chave=[chave] if isinstance(chave, str) else list(chave),
                comparar=list(item.get("comparar", [])),
                somar=list(item.get("somar", [])),
            )
        )

    regras = [Regra(nome=r["nome"], sql=r["sql"]) for r in bruto.get("regras_destino", [])]

    return Config(
        origem=_expandir(bruto["origem"]),
        destino=_expandir(bruto["destino"]),
        tolerancia_valor=float(bruto.get("tolerancia_valor", 0.01)),
        comparacoes=comparacoes,
        regras_destino=regras,
    )
