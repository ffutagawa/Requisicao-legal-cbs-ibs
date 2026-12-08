# 02 · Análise de impacto

> Dados da carteira são **fictícios** e geram-se com `scripts/gerar_dados.py`. Os blocos entre marcadores `AUTO` são
> reescritos a cada execução; não edite dentro deles.

## 1. Pergunta que a análise responde

Quais **clientes**, **documentos** e **módulos do ERP** são atingidos, **quando** cada um passa a ser exigido e **quanto risco** isso representa hoje?

## 2. Regra de prazo por obrigação

Uma **obrigação** é um documento fiscal de um cliente. O prazo vem da combinação documento × regime:

| Situação | Prazo legal |
|---|---|
| Qualquer documento de optante do **Simples Nacional** | 01/01/2027 |
| NF-e, NFC-e, CT-e, MDF-e (demais regimes) | 03/08/2026 |
| NFS-e de serviços gerais (demais regimes) | 01/10/2026 |
| NFS-e de locação e cessão (demais regimes) | 01/12/2026 |
| NF-e monofásica (combustíveis) e NF-e de importação | 01/01/2027 |

Fonte: Ato Conjunto RFB/CGIBS nº 4/2026. A consulta `Q4` em `sql/02_consultas.sql` confere que nenhum prazo cadastrado diverge desta regra.

## 3. Exposição da carteira

### 3.1 Obrigações por documento e regime

<!-- AUTO:doc_regime -->
| Documento | Prazo (demais regimes) | Lucro Real | Lucro Presumido | Simples Nacional (prazo 01/01/2027) | Total |
|---|---|---|---|---|---|
| NF-e | 03/08/2026 | 6 | 20 | 12 | 38 |
| NFC-e | 03/08/2026 | 4 | 17 | 15 | 36 |
| CT-e | 03/08/2026 | 0 | 4 | 0 | 4 |
| MDF-e | 03/08/2026 | 2 | 8 | 0 | 10 |
| NFS-e | 01/10/2026 | 1 | 3 | 1 | 5 |
| NFS-e locação/cessão | 01/12/2026 | 0 | 1 | 0 | 1 |
| NF-e monofásica | 01/01/2027 | 0 | 1 | 3 | 4 |
| NF-e importação | 01/01/2027 | 1 | 2 | 2 | 5 |
| **Total** |  | 14 | 56 | 33 | 103 |
<!-- /AUTO -->

### 3.2 Situação por onda

<!-- AUTO:onda -->
| Onda | Prazo | Obrigações | Concluídas | Em homologação | Em desenvolvimento | Não iniciado | Clientes com item aberto |
|---|---|---|---|---|---|---|---|
| Onda 1 | 03/08/2026 | 61 | 57 | 4 | 0 | 0 | 4 |
| Onda 2 | 01/10/2026 | 4 | 2 | 2 | 0 | 0 | 2 |
| Onda 3 | 01/12/2026 | 1 | 1 | 0 | 0 | 0 | 0 |
| Onda 4 | 01/01/2027 | 37 | 9 | 9 | 15 | 4 | 18 |
| **Total** |  | 103 | 69 | 15 | 15 | 4 | 24 |

Posição em 07/12/2026. A linha de total de clientes conta cada cliente uma só vez.
<!-- /AUTO -->

## 4. Regra de classificação de risco

Aplicada a cada obrigação **aberta** (não concluída), em ordem:

| Ordem | Condição | Risco |
|---|---|---|
| 1 | Prazo legal já vencido e obrigação não concluída | **Crítico** |
| 2 | Não iniciada e a 45 dias ou menos do prazo | **Crítico** |
| 3 | Em desenvolvimento e a 30 dias ou menos do prazo | **Alto** |
| 4 | Demais casos abertos (inclui "em homologação") | **Médio** |

A mesma regra existe em dois lugares independentes, e o `validar.py` confere que dão o mesmo resultado nas 103 obrigações: o gerador de dados (Python) e a consulta `Q3` (SQL).

<!-- AUTO:risco -->
| Risco | Obrigações |
|---|---|
| Crítico | 10 |
| Alto | 15 |
| Médio | 9 |
| Concluído | 69 |
<!-- /AUTO -->

## 5. Módulos do ERP afetados

| Módulo | Documentos | O que muda | Requisitos |
|---|---|---|---|
| Cadastros | Todos que vendem produto | CST de IBS/CBS e cClassTrib no produto; validação de NCM com 8 dígitos | RQ-03 |
| Fiscal (parametrização) | Todos | Alíquotas de teste de 2026 por vigência; regime do cliente; trilha de auditoria | RQ-01, RQ-08, RQ-09, RQ-13 |
| Faturamento | NF-e, NFC-e | Grupo IBSCBS no XML; pré-validação antes de transmitir; devoluções e complementares | RQ-02, RQ-12, RQ-14 |
| Transporte | CT-e, CT-e OS, MDF-e | Campos de IBS/CBS conforme o leiaute de cada modelo | RQ-04, RQ-05 |
| Serviços | NFS-e | Campos de IBS/CBS; arredondamento por item e total | RQ-06, RQ-07 |
| Importação | NF-e de importação | Vínculo com a Duimp | RQ-10 |
| Entradas e compras | NF-e de entrada | **A avaliar** (créditos). Fora desta versão | — |
| Apuração e recolhimento | — | **Fora do escopo** | — |

## 6. Principais achados (dados fictícios)

1. **A Onda 4 concentra o trabalho que falta.** São 28 obrigações abertas, em 18 clientes, e 25 delas são de optantes do Simples Nacional, a 25 dias do prazo de 01/01/2027.
2. **O cadastro de produto é o gargalo recorrente.** São 43 produtos (8,5% dos 504) sem CST ou cClassTrib, e 35 deles (81%) estão em clientes que ainda têm obrigação aberta. Esse também foi o motivo mais citado nos atrasos de entrega.
3. **Houve atraso real nas ondas já exigíveis.** Das 69 obrigações concluídas, 14 (20%) foram entregues após o prazo, 12 delas na Onda 1. Outras 6 seguem abertas e vencidas.
4. **Falta ambiente de homologação em 11 dos 52 clientes.** Quatro das obrigações abertas da Onda 4 estão nesse grupo e precisam de plano alternativo de teste.

## 7. Premissas e dependências

- A área Fiscal define a regra tributária de cada produto; sem essa definição o cadastro não avança (a causa "Regra fiscal indefinida" aparece em 14 das 96 ocorrências).
- Os leiautes publicados podem ser ajustados; qualquer novo ato dispara a reavaliação deste documento (RQ-16).
- A regra automática de rejeição pela SEFAZ para documentos sem o grupo IBSCBS foi **postergada sem nova data** segundo nota da SEFAZ-ES de 07/04/2026. O projeto não depende dela: a pré-validação interna (RQ-12) protege o cliente com ou sem a rejeição.
