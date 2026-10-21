# Migration Validator

Ferramenta em Python que **compara a base de origem com a de destino depois de uma migração** e gera um relatório com tudo que não bateu.

Em migração de dados, "a contagem bateu" não quer dizer que deu certo. No exemplo deste repositório, a tabela de alunos tem **150 linhas dos dois lados**, e mesmo assim há 3 alunos que não chegaram, 2 migrados em dobro e 1 registro de teste esquecido. Um erro esconde o outro na contagem. Este projeto existe para pegar exatamente isso.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square)
![pytest](https://img.shields.io/badge/testes-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

## O que ele verifica

Para cada tabela configurada:

| Verificação | O que pega |
|---|---|
| Contagem de linhas | diferença de quantidade |
| Chave repetida (origem e destino) | registro migrado duas vezes |
| Faltando no destino | registro que não chegou |
| Sobrando no destino | registro de teste, lixo ou carga repetida |
| Valores diferentes | coluna a coluna: nome sem acento, data com dia e mês trocados, valor alterado |
| Soma de valores | diferença financeira total |

E **regras do destino**: consultas SQL que precisam voltar vazias, como parcelas órfãs (apontando para pessoa que não existe) ou o mesmo CPF em pessoas diferentes.

Cuidados na comparação:
- CPF e outros códigos são comparados **como texto**, para não perder o zero à esquerda.
- Valores aceitam uma **tolerância** configurável (centavos de arredondamento).
- Espaço nas pontas e campo vazio × nulo não contam como diferença; espaço duplo no meio do nome conta.

## Como usar

```bash
pip install -r requirements.txt

# 1. gera as bases de exemplo (fictícias)
python samples/gerar_bases.py

# 2. roda a validação
python -m migration_validator config/exemplo_escola.yaml --saida reports/relatorio.md
```

Saída no terminal:

```text
[OK   ] Alunos · Contagem de linhas: origem 150 × destino 150 (diferença +0)
[FALHA] Alunos · Chave repetida no destino: 2 chaves repetidas (2 linhas a mais)
[FALHA] Alunos · Faltando no destino: 3 registros da origem não chegaram
[FALHA] Alunos · Valores diferentes: nome: 2, nascimento: 2, cpf: 1
[FALHA] Parcelas · Soma de valor: origem 2.253.228,00 × destino 2.197.661,36 (diferença -55.566,64)
[FALHA] Regras do destino · Parcela apontando para pessoa que não existe: 3 linhas
...
6/16 OK · relatório em reports/relatorio.md
```

O relatório completo, com exemplos de cada problema, está em [`docs/exemplo_relatorio.md`](docs/exemplo_relatorio.md).

O programa termina com **código 1 quando encontra problema**, então dá para usar num pipeline de CI ou num `.bat` agendado.

## Configuração

Tudo fica num arquivo YAML: as duas conexões, uma consulta por lado e a chave de comparação. As consultas fazem o "de-para" entre os nomes antigos e novos, então o validador não precisa saber nada do sistema.

```yaml
origem: sqlite:///samples/origem.db
destino: mysql+pymysql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}/${DB_NAME}
tolerancia_valor: 0.01

comparacoes:
  - nome: Parcelas
    origem_sql: SELECT COD_PARCELA AS id, VALOR AS valor FROM PARCELAS
    destino_sql: SELECT id_origem AS id, valor FROM parcela
    chave: id
    comparar: [valor]
    somar: [valor]

regras_destino:
  - nome: Parcela órfã
    sql: SELECT p.id FROM parcela p LEFT JOIN pessoa pe ON pe.id = p.id_pessoa WHERE pe.id IS NULL
```

Funciona com qualquer banco que o SQLAlchemy conecta (SQLite, MySQL, SQL Server, PostgreSQL, Firebird...). **A senha vem de variável de ambiente** (`${DB_PASSWORD}`), nunca do arquivo.

## Bases de exemplo

`samples/gerar_bases.py` cria duas bases SQLite **com dados inventados**: um sistema "antigo" (`ALUNOS`, `PARCELAS`) e um "novo" (`pessoa`, `parcela`). No destino entram de propósito os defeitos que mais aparecem em migração real:

- alunos e parcelas que não chegaram
- aluno migrado duas vezes
- registro de teste que ficou no destino
- nome que perdeu o acento e nome com espaço duplo
- data de nascimento com dia e mês trocados
- CPF de um aluno gravado em outro
- valores alterados (um deles dentro da tolerância, que **não** deve ser apontado)
- parcelas apontando para pessoa que não existe

## Testes

```bash
python -m pytest
```

Os testes geram as bases e conferem que o validador encontra **cada um** dos defeitos colocados, nem a mais nem a menos.

## Como eu trabalho com migração

Este projeto é a parte "conferir depois" de um método que uso no dia a dia:

1. **Conferir antes**: listar o que vai ser alterado, só com SELECT.
2. **Backup** das linhas que serão mexidas.
3. **Aplicar dentro de transação**, com o `COMMIT` só depois de ver os números.
4. **Conferir depois**: origem × destino, com regras que precisam voltar vazias.

## Estrutura

```text
migration-validator/
├── config/exemplo_escola.yaml     # comparações e regras do exemplo
├── docs/exemplo_relatorio.md      # relatório gerado
├── migration_validator/
│   ├── checks.py                  # verificações (sem acesso a banco, fácil de testar)
│   ├── config.py                  # leitura do YAML
│   ├── report.py                  # relatório em Markdown
│   ├── runner.py                  # lê as bases e roda as verificações
│   └── cli.py                     # linha de comando
├── samples/gerar_bases.py         # bases fictícias com defeitos conhecidos
└── tests/
```

## Próximos passos

- [ ] Relatório também em Excel, uma aba por verificação
- [ ] Comparação em lotes para tabelas com milhões de linhas
- [ ] Exemplo com Firebird como origem

---

Feito por [Henrique Souza](https://www.linkedin.com/in/henrique-souza99).
