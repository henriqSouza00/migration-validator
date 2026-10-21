"""Gera duas bases SQLite FICTÍCIAS para demonstrar o validador.

- origem.db  -> imita um sistema antigo (tabelas em maiúsculas: ALUNOS, PARCELAS)
- destino.db -> imita o sistema novo (pessoa, parcela), já com defeitos de migração

Todos os nomes e CPFs são inventados. Os defeitos colocados no destino são os
que mais aparecem em migração de verdade e estão listados em DEFEITOS.

Uso: python samples/gerar_bases.py [pasta]
"""

import random
import sqlite3
import sys
from datetime import date
from pathlib import Path

QT_ALUNOS = 150
PARCELAS_POR_ALUNO = 12

# Defeitos colocados de propósito no destino
ALUNOS_NAO_MIGRADOS = [7, 42, 99]          # nem o aluno nem as parcelas chegaram
ALUNOS_DUPLICADOS = [15, 88]               # migrados duas vezes
PESSOA_DE_TESTE = 9999                     # sobrou no destino, não existe na origem
NOME_SEM_ACENTO = 23                       # JOÃO -> JOAO
NOME_ESPACO_DUPLO = 61                     # "MARIA SILVA" -> "MARIA  SILVA"
NASCIMENTO_INVERTIDO = [30, 77]            # dia e mês trocados
CPF_TROCADO = (120, 121)                   # o 120 recebeu o CPF do 121
PARCELAS_NAO_MIGRADAS = [205, 610, 1111, 1500]
PARCELAS_VALOR_ERRADO = {13: 0.10, 300: -25.00, 777: 50.00, 1024: 0.01, 1700: -150.00}
PARCELAS_VENCIMENTO_ERRADO = [400, 1300]
PARCELAS_ORFAS = [50, 900, 1650]           # apontam para pessoa que não existe

DEFEITOS = {
    "alunos_faltando": len(ALUNOS_NAO_MIGRADOS),
    "alunos_chave_repetida": len(ALUNOS_DUPLICADOS),
    "alunos_sobrando": 1,
    "alunos_divergencias": {"nome": 2, "nascimento": 2, "cpf": 1},
    "parcelas_faltando": len(ALUNOS_NAO_MIGRADOS) * PARCELAS_POR_ALUNO + len(PARCELAS_NAO_MIGRADAS),
    # 0.01 fica dentro da tolerância, por isso 4 e não 5
    "parcelas_divergencias": {"valor": 4, "vencimento": 2, "aluno": len(PARCELAS_ORFAS)},
    "parcelas_orfas": len(PARCELAS_ORFAS),
    "cpf_repetido": 1,
}

NOMES = ["ANA", "BRUNO", "CARLA", "DANIEL", "EDUARDA", "FELIPE", "GABRIELA", "HEITOR",
         "ISABELA", "JÚLIA", "LUCAS", "MARINA", "NICOLAS", "OLÍVIA", "PEDRO", "RAFAELA",
         "SOFIA", "THIAGO", "VALENTINA", "VÍTOR"]
SOBRENOMES = ["ALMEIDA", "BARBOSA", "CARVALHO", "DIAS", "FERREIRA", "GOMES", "LIMA",
              "MARTINS", "NOGUEIRA", "OLIVEIRA", "PEREIRA", "RIBEIRO", "SANTOS", "SOUZA",
              "TEIXEIRA", "VIEIRA"]


def _cpf(rng: random.Random) -> str:
    # Formato de CPF, mas número aleatório (não é CPF válido de ninguém)
    return "".join(str(rng.randint(0, 9)) for _ in range(11))


def _alunos(rng: random.Random) -> list[tuple]:
    alunos = []
    for cod in range(1, QT_ALUNOS + 1):
        nome = f"{rng.choice(NOMES)} {rng.choice(SOBRENOMES)} {rng.choice(SOBRENOMES)}"
        nasc = date(rng.randint(2008, 2019), rng.randint(1, 12), rng.randint(1, 28))
        alunos.append([cod, nome, _cpf(rng), nasc.isoformat()])

    alunos[NOME_SEM_ACENTO - 1][1] = "JOÃO PEREIRA LIMA"
    alunos[NOME_ESPACO_DUPLO - 1][1] = "MARIA SILVA SANTOS"
    alunos[4][2] = "01234567890"  # CPF com zero à esquerda: precisa continuar texto
    for cod in NASCIMENTO_INVERTIDO:
        alunos[cod - 1][3] = date(2012, 3, 8 + cod % 4).isoformat()
    return [tuple(a) for a in alunos]


def _parcelas(rng: random.Random) -> list[tuple]:
    parcelas, cod = [], 1
    for aluno in range(1, QT_ALUNOS + 1):
        valor = rng.choice([850.00, 1120.50, 1390.00, 1675.25])
        for mes in range(1, PARCELAS_POR_ALUNO + 1):
            parcelas.append((cod, aluno, date(2026, mes, 10).isoformat(), valor))
            cod += 1
    return parcelas


def gerar(pasta: str | Path = "samples") -> tuple[Path, Path]:
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    alunos, parcelas = _alunos(rng), _parcelas(rng)

    # ------------------------------------------------------------ origem
    caminho_origem = pasta / "origem.db"
    caminho_origem.unlink(missing_ok=True)
    with sqlite3.connect(caminho_origem) as db:
        db.execute("CREATE TABLE ALUNOS (COD_ALUNO INTEGER PRIMARY KEY, NOME TEXT,"
                   " CPF TEXT, NASCIMENTO TEXT)")
        db.execute("CREATE TABLE PARCELAS (COD_PARCELA INTEGER PRIMARY KEY, COD_ALUNO INTEGER,"
                   " VENCIMENTO TEXT, VALOR REAL)")
        db.executemany("INSERT INTO ALUNOS VALUES (?, ?, ?, ?)", alunos)
        db.executemany("INSERT INTO PARCELAS VALUES (?, ?, ?, ?)", parcelas)

    # ------------------------------------------------------------ destino (com defeitos)
    caminho_destino = pasta / "destino.db"
    caminho_destino.unlink(missing_ok=True)
    cpf_por_aluno = {a[0]: a[2] for a in alunos}
    with sqlite3.connect(caminho_destino) as db:
        db.execute("CREATE TABLE pessoa (id INTEGER PRIMARY KEY, id_origem INTEGER, nome TEXT,"
                   " cpf TEXT, nascimento TEXT)")
        db.execute("CREATE TABLE parcela (id INTEGER PRIMARY KEY, id_origem INTEGER,"
                   " id_pessoa INTEGER, vencimento TEXT, valor REAL)")

        id_pessoa = {}
        for cod, nome, cpf, nasc in alunos:
            if cod in ALUNOS_NAO_MIGRADOS:
                continue
            if cod == NOME_SEM_ACENTO:
                nome = nome.replace("JOÃO", "JOAO")
            if cod == NOME_ESPACO_DUPLO:
                nome = nome.replace("MARIA SILVA", "MARIA  SILVA")
            if cod in NASCIMENTO_INVERTIDO:
                a, m, d = nasc.split("-")
                nasc = f"{a}-{d}-{m}"
            if cod == CPF_TROCADO[0]:
                cpf = cpf_por_aluno[CPF_TROCADO[1]]
            cur = db.execute("INSERT INTO pessoa (id_origem, nome, cpf, nascimento)"
                             " VALUES (?, ?, ?, ?)", (cod, nome, cpf, nasc))
            id_pessoa[cod] = cur.lastrowid
            if cod in ALUNOS_DUPLICADOS:
                db.execute("INSERT INTO pessoa (id_origem, nome, cpf, nascimento)"
                           " VALUES (?, ?, ?, ?)", (cod, nome, cpf, nasc))

        db.execute("INSERT INTO pessoa (id_origem, nome, cpf, nascimento)"
                   " VALUES (?, 'TESTE MIGRACAO', NULL, NULL)", (PESSOA_DE_TESTE,))

        for cod, aluno, venc, valor in parcelas:
            if aluno in ALUNOS_NAO_MIGRADOS or cod in PARCELAS_NAO_MIGRADAS:
                continue
            valor = round(valor + PARCELAS_VALOR_ERRADO.get(cod, 0), 2)
            if cod in PARCELAS_VENCIMENTO_ERRADO:
                venc = venc.replace("-10", "-01")
            pessoa = 99999 if cod in PARCELAS_ORFAS else id_pessoa[aluno]
            db.execute("INSERT INTO parcela (id_origem, id_pessoa, vencimento, valor)"
                       " VALUES (?, ?, ?, ?)", (cod, pessoa, venc, valor))

    return caminho_origem, caminho_destino


if __name__ == "__main__":
    origem, destino = gerar(sys.argv[1] if len(sys.argv) > 1 else "samples")
    print(f"Bases geradas: {origem} e {destino}")
