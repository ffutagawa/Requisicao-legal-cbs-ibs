# 06 · Riscos e RACI

> Registro **fictício** com base nos dados simulados da carteira. Escala de 1 a 5; nível = probabilidade × impacto.

## 1. Registro de riscos

| ID | Risco | Causa | Prob. | Imp. | Nível | Resposta | Dono | Gatilho de revisão |
|---|---|---|---|---|---|---|---|---|
| R01 | Cronograma legal muda de novo | O calendário já foi ajustado em 31/07/2026 | 4 | 3 | 12 | Aceitar e monitorar: RQ-16 reabre a análise a cada novo ato; datas lidas de uma tabela, não fixadas no código | Governança | Novo ato, nota técnica ou adiamento |
| R02 | Cadastro de produto incompleto | 43 produtos sem CST ou cClassTrib (8,5%); 37 de 96 ocorrências | 5 | 4 | 20 | Mitigar: bloqueio no cadastro (RQ-03), consulta `Q1` semanal, mutirão com o Fiscal | Fiscal | Pendências acima de 5% por cliente |
| R03 | Rejeição automática da SEFAZ ativada sem aviso | Regra UB12-10 postergada, sem nova data | 3 | 5 | 15 | Mitigar: pré-validação interna (RQ-12) elimina a dependência da data | Sustentação | Comunicado da SEFAZ ou ENCAT |
| R04 | Onda 4 concentrada em pouco tempo | 28 obrigações abertas em 18 clientes, 25 dias para o prazo | 4 | 5 | 20 | Mitigar: piloto em 19/12, lotes até 30/12, priorizar "não iniciados" (`Q5`) | Sustentação | Menos de 70% concluído em 24/12 |
| R05 | Cliente sem ambiente de homologação | 11 dos 52 clientes; 4 obrigações abertas da Onda 4 | 4 | 3 | 12 | Mitigar: roteiro de teste assistido e conferência pós-implantação | Homologação | Cliente sem teste até 28/12 |
| R06 | Defeito de cálculo na implantação | DEF-04 (arredondamento) já gerou rollback na Onda 2 | 3 | 4 | 12 | Mitigar: casos de teste de arredondamento em toda onda; rollback ensaiado (RQ-17) | Desenvolvimento | Defeito de severidade Alta aberto |
| R07 | Regra tributária indefinida pelo Fiscal | "Regra fiscal indefinida" em 14 de 96 ocorrências | 3 | 4 | 12 | Mitigar: dono da decisão fiscal nomeado por onda; prazo interno de resposta | Fiscal | Decisão pendente há mais de 5 dias |
| R08 | Falta de evidência em auditoria | Evidência feita no fim, de memória | 2 | 4 | 8 | Mitigar: teste aprovado exige evidência (`Q8`); trilha de auditoria (RQ-13) | Governança | Qualquer `Q8` com linhas |
| R09 | Atraso por homologação lenta do cliente | "Homologação do cliente lenta" entre as causas de atraso | 3 | 3 | 9 | Mitigar: janela de homologação com data-limite; escalonamento ao gestor da conta | Sustentação | Cliente parado 5 dias |
| R10 | Implantação na virada do ano | Janela perto de 31/12 e 01/01 (feriado) | 3 | 5 | 15 | Mitigar: congelamento em 31/12, plantão de virada, rollback pronto | Sustentação | Mudança emergencial após 30/12 |

Níveis: **até 8** baixo · **9 a 14** médio · **15 ou mais** alto.

## 2. RACI

**R** = executa · **A** = responde pelo resultado (um só por linha) · **C** = consultado · **I** = informado

| Atividade | Fiscal | Sustentação (Service Desk) | Desenvolvimento | Homologação (QA) | CAB / Governança | Cliente |
|---|---|---|---|---|---|---|
| Monitorar legislação e abrir a requisição | A/R | C | I | I | I | — |
| Registrar e classificar a requisição (padrão x mudança) | C | A/R | I | I | C | — |
| Atender requisição padrão pelo catálogo | C | A/R | I | I | — | I |
| Abrir a RFC e analisar impacto e riscos | C | R | C | C | A | I |
| Planejar ondas, testes e rollback | C | A | R | R | C | I |
| Desenvolver e pré-validar | C | I | A/R | C | — | — |
| Executar testes e registrar evidências | C | I | C | A/R | — | — |
| Validar o resultado com a norma | A/R | I | I | C | — | — |
| Registrar a GMUD | I | A/R | C | C | I | — |
| Aprovar a GMUD | C | C | C | C | A/R | — |
| Implantar por onda | I | A | R | C | I | C |
| Validar notas em produção | C | A/R | I | I | I | R |
| Acionar rollback | C | A | R | C | I | I |
| Consolidar evidências e encerrar | I | A/R | C | C | I | — |
| Revisar lições e melhorias | C | R | C | C | A | — |

## 3. Como este documento é usado

- Os riscos **R01 a R10** são revisados a cada GMUD e a cada novo ato legal.
- Cada risco aparece no painel ou nas consultas (`Q1`, `Q5`, `Q8`) para não depender de memória.
- O RACI foi desenhado para ter **uma só pessoa "A" por atividade**, o que o fluxo TO-BE (`bpmn/adequacao-legal-to-be.bpmn`) espelha nas raias.
