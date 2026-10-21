# Relatório de validação da migração

Gerado em 21/10/2026 11:03  
**6 de 16 verificações OK** · 10 com problema

## Resumo

| Comparação | Verificação | Status | Resultado |
|---|---|---|---|
| Alunos | Contagem de linhas | ✅ OK | origem 150 × destino 150 (diferença +0) |
| Alunos | Chave repetida na origem | ✅ OK | nenhuma |
| Alunos | Chave repetida no destino | ❌ FALHA | 2 chaves repetidas (2 linhas a mais) |
| Alunos | Faltando no destino | ❌ FALHA | 3 registros da origem não chegaram |
| Alunos | Sobrando no destino | ❌ FALHA | 1 registro no destino não existe na origem |
| Alunos | Valores diferentes | ❌ FALHA | nome: 2, nascimento: 2, cpf: 1 |
| Parcelas | Contagem de linhas | ❌ FALHA | origem 1800 × destino 1760 (diferença -40) |
| Parcelas | Chave repetida na origem | ✅ OK | nenhuma |
| Parcelas | Chave repetida no destino | ✅ OK | nenhuma |
| Parcelas | Faltando no destino | ❌ FALHA | 40 registros da origem não chegaram |
| Parcelas | Sobrando no destino | ✅ OK | nenhum |
| Parcelas | Valores diferentes | ❌ FALHA | valor: 4, aluno: 3, vencimento: 2 |
| Parcelas | Soma de valor | ❌ FALHA | origem 2.253.228,00 × destino 2.197.661,36 (diferença -55.566,64) |
| Regras do destino | Parcela apontando para pessoa que não existe | ❌ FALHA | 3 linhas |
| Regras do destino | Mesmo CPF em pessoas diferentes | ❌ FALHA | 1 linha |
| Regras do destino | Parcela com valor zerado ou negativo | ✅ OK | nenhuma |

## Detalhes dos problemas

### Alunos — Chave repetida no destino

2 chaves repetidas (2 linhas a mais)

| id | vezes |
|---|---|
| 15 | 2 |
| 88 | 2 |

### Alunos — Faltando no destino

3 registros da origem não chegaram

| id | nome | cpf | nascimento |
|---|---|---|---|
| 7 | EDUARDA MARTINS NOGUEIRA | 96532871012 | 2019-10-14 |
| 42 | MARINA CARVALHO PEREIRA | 71657262849 | 2008-07-27 |
| 99 | VÍTOR SANTOS FERREIRA | 92706537947 | 2010-03-27 |

### Alunos — Sobrando no destino

1 registro no destino não existe na origem

| id | nome | cpf | nascimento |
|---|---|---|---|
| 9999 | TESTE MIGRACAO | *(vazio)* | *(vazio)* |

### Alunos — Valores diferentes

nome: 2, nascimento: 2, cpf: 1

| id | coluna | origem | destino |
|---|---|---|---|
| 23 | nome | JOÃO PEREIRA LIMA | JOAO PEREIRA LIMA |
| 30 | nascimento | 2012-03-10 | 2012-10-03 |
| 61 | nome | MARIA SILVA SANTOS | MARIA  SILVA SANTOS |
| 77 | nascimento | 2012-03-09 | 2012-09-03 |
| 120 | cpf | 95900109439 | 47364710276 |

### Parcelas — Contagem de linhas

origem 1800 × destino 1760 (diferença -40)

### Parcelas — Faltando no destino

40 registros da origem não chegaram

*Mostrando 10 de 40.*

| id | aluno | vencimento | valor |
|---|---|---|---|
| 73 | 7 | 2026-01-10 | 1675.25 |
| 74 | 7 | 2026-02-10 | 1675.25 |
| 75 | 7 | 2026-03-10 | 1675.25 |
| 76 | 7 | 2026-04-10 | 1675.25 |
| 77 | 7 | 2026-05-10 | 1675.25 |
| 78 | 7 | 2026-06-10 | 1675.25 |
| 79 | 7 | 2026-07-10 | 1675.25 |
| 80 | 7 | 2026-08-10 | 1675.25 |
| 81 | 7 | 2026-09-10 | 1675.25 |
| 82 | 7 | 2026-10-10 | 1675.25 |

### Parcelas — Valores diferentes

valor: 4, aluno: 3, vencimento: 2

| id | coluna | origem | destino |
|---|---|---|---|
| 13 | valor | 1390.0 | 1390.1 |
| 50 | aluno | 5 | *(vazio)* |
| 300 | valor | 1120.5 | 1095.5 |
| 400 | vencimento | 2026-04-10 | 2026-04-01 |
| 777 | valor | 1390.0 | 1440.0 |
| 900 | aluno | 75 | *(vazio)* |
| 1300 | vencimento | 2026-04-10 | 2026-04-01 |
| 1650 | aluno | 138 | *(vazio)* |
| 1700 | valor | 1675.25 | 1525.25 |

### Parcelas — Soma de valor

origem 2.253.228,00 × destino 2.197.661,36 (diferença -55.566,64)

### Regras do destino — Parcela apontando para pessoa que não existe

3 linhas

| id | id_origem | id_pessoa |
|---|---|---|
| 50 | 50 | 99999 |
| 874 | 900 | 99999 |
| 1610 | 1650 | 99999 |

### Regras do destino — Mesmo CPF em pessoas diferentes

1 linha

| cpf | pessoas | ids_origem |
|---|---|---|
| 47364710276 | 2 | 120,121 |
