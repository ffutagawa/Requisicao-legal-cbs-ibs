# Gestão de requisições: exigência legal CBS/IBS no ERP

Como uma **exigência legal** (a Reforma Tributária do consumo) entra no Service Desk como **requisição**, é triada e **classificada como mudança normal (RFC)** pelos critérios do ITIL 4, passa por GMUD, é implantada por ondas e deixa **evidência rastreável**, do texto da norma ao teste que a comprova. Os pedidos padrão que surgem no caminho (carga de classificação, homologação, teste assistido) seguem um **catálogo de requisições**.

> **Dados fictícios.** A empresa, os 52 clientes, os status, os defeitos e as ocorrências são simulados. As **normas e os prazos são reais**, consultados em 07/12/2026 (Ato Conjunto RFB/CGIBS nº 4/2026), e podem mudar. Veja [fontes e limitações](docs/08-fontes-e-limitacoes.md). Não é consultoria tributária.

## O que este projeto mostra

- **Requisição de origem legal** com norma, prazo, escopo e critérios de aceite.
- **Triagem requisição × mudança**: por que esta demanda não é requisição padrão e vira RFC (ITIL 4).
- **Catálogo de requisições** relacionadas, com aprovação e SLA de exemplo.
- **Análise de impacto** por documento, regime, módulo e cliente, com **regra de risco** explícita.
- **Rastreabilidade** norma → requisito → teste → evidência → GMUD, verificada por script.
- **GMUD com plano de rollback** e um caso real de rollback no histórico (Onda 2).
- **Controles preventivos**: pré-validação antes de transmitir e trilha de auditoria da parametrização.
- **Dados e SQL**: consultas que viram lista de tarefas (cadastro incompleto, fila da Onda 4, Pareto de causas).
- **BPMN 2.0 AS-IS e TO-BE** com raias, RACI e pontos de dor anotados.
- **Painel** interativo, autocontido, com tema claro e escuro.

## Resultado em 07/12/2026 (carteira fictícia)

A carteira tem **103 obrigações** (documento fiscal × cliente) em 52 clientes: **69 concluídas**, 15 em homologação, 15 em desenvolvimento e 4 não iniciadas. **10 em risco crítico**: 6 já vencidas (Ondas 1 e 2) e 4 da Onda 4 ainda não iniciadas, a 25 dias de 01/01/2027.

| O que os dados dizem | Número |
|---|---|
| Obrigações da Onda 4 ainda abertas | 28, em 18 clientes (25 de optantes do Simples Nacional) |
| Obrigações concluídas após o prazo legal | 14 de 69 (20%), 12 delas na Onda 1 |
| Ocorrências causadas por cadastro de produto incompleto | 37 de 96 (39%), a maior causa |
| Produtos sem CST ou cClassTrib | 43 produtos (8,5% de 504); 81% em clientes com obrigação ainda aberta |
| Clientes sem ambiente de homologação | 11 de 52 |

**Conclusão do caso:** o gargalo não é o código, é o **cadastro de produto e a decisão fiscal**. Por isso o plano da Onda 4 começa pela limpeza do cadastro e por um piloto, antes de qualquer lote.

![Painel de acompanhamento](docs/img/painel.png)

**[Abrir o painel interativo](https://ffutagawa.github.io/Requisicao-legal-cbs-ibs/dashboard/)**. Também funciona offline: abra `dashboard/index.html` no navegador, sem servidor.

## Fluxo TO-BE

![Fluxo TO-BE](bpmn/adequacao-legal-to-be.svg)

O fluxo mostra a decisão **requisição padrão × mudança** logo após o registro. O fluxo **AS-IS** (a situação-problema, com demanda avulsa, sem classificação e sem evidência) está em [`bpmn/adequacao-legal-as-is.svg`](bpmn/adequacao-legal-as-is.svg). Os arquivos `.bpmn` abrem em Bizagi Modeler, bpmn.io e Camunda Modeler.

## Documentos

| # | Documento | Conteúdo |
|---|---|---|
| 01 | [Ficha da requisição](docs/01-ficha-requisicao.md) | Norma de origem, **classificação requisição × mudança**, escopo, aceite, histórico |
| 02 | [Análise de impacto](docs/02-analise-impacto.md) | Prazos, exposição da carteira, regra de risco, achados |
| 03 | [Matriz de rastreabilidade](docs/03-matriz-rastreabilidade.md) | Norma → requisito → teste → GMUD (gerada) |
| 04 | [Plano e resultados de testes](docs/04-plano-testes.md) | 32 casos, defeitos e critérios de aceite (gerado) |
| 05 | [GMUD da Onda 4](docs/05-gmud-implantacao-rollback.md) | Implantação, rollback, comunicação |
| 06 | [Riscos e RACI](docs/06-riscos-raci.md) | 10 riscos e responsabilidades |
| 07 | [Mapeamento de controles](docs/07-mapeamento-controles.md) | COBIT 2019, ITIL 4 e ISO/IEC 27001 |
| 08 | [Fontes e limitações](docs/08-fontes-e-limitacoes.md) | O que é real, o que é fictício, o que não foi conferido |
| 09 | [Catálogo de requisições](docs/09-catalogo-requisicoes.md) | Itens padrão, aprovação, SLA de exemplo e o que vira mudança |

## Estrutura

```
├── README.md
├── docs/            documentos 01 a 09 (03 e 04 são gerados)
├── bpmn/            AS-IS e TO-BE em .bpmn (BPMN 2.0) e .svg
├── sql/             01_schema.sql (T-SQL) e 02_consultas.sql (10 consultas)
├── data/            CSVs fictícios: clientes, obrigações, produtos, ocorrências, GMUDs, requisitos, testes...
├── dashboard/       painel HTML autocontido
├── evidencias/      fichas de evidência (modelo, fictícias)
└── scripts/         gerar_dados.py · gerar_bpmn.py · gerar_painel.py · validar.py
```

## Como reproduzir

Requer apenas Python 3.9 ou superior (sem dependências externas).

```bash
python3 scripts/gerar_dados.py    # CSVs, matriz, plano de testes, tabelas da análise
python3 scripts/gerar_bpmn.py     # .bpmn e .svg
python3 scripts/gerar_painel.py   # dashboard/index.html
python3 scripts/validar.py        # confere rastreabilidade, SQL, números dos documentos e BPMN
```

O `validar.py` é parte do projeto, não um extra: ele garante que a **matriz bate com os testes**, que **todo teste aprovado tem evidência**, que os **prazos respeitam a regra do Ato Conjunto**, que a **classificação de risco em SQL é igual à do gerador** e que os **números citados nos documentos batem com os dados**.

## Consultas SQL em destaque

| Consulta | Pergunta | Uso |
|---|---|---|
| `Q1` | Quais produtos estão sem CST ou cClassTrib? | Lista de tarefas do Fiscal antes de cada onda |
| `Q3` | Qual o risco de cada obrigação hoje? | Alimenta a fila de ação |
| `Q4` | Algum prazo cadastrado diverge da regra legal? | Controle de integridade (esperado: 0 linhas) |
| `Q5` | Quem fazer primeiro na Onda 4? | Fila priorizada |
| `Q6` | Quais causas explicam as ocorrências? | Pareto para melhoria contínua |
| `Q8` | Há teste aprovado sem evidência? | Controle de auditoria (esperado: 0 linhas) |

## Limitações

- As consultas estão em T-SQL e foram **executadas em SQLite** por tradução mecânica; não foram executadas em SQL Server.
- Os `.bpmn` não foram abertos no Bizagi Modeler; a imagem SVG foi conferida visualmente.
- Artigos da LC 214/2025 e códigos COBIT/ISO não foram conferidos contra o texto oficial.
- Detalhes completos em [docs/08](docs/08-fontes-e-limitacoes.md).

## Competências demonstradas

Gestão de requisições e catálogo · classificação requisição × mudança · gestão de mudanças (GMUD, CAB, rollback) · conformidade regulatória · ITIL 4 · COBIT 2019 · BPMN 2.0 · análise de risco · SQL · rastreabilidade e evidências · visualização de dados.
