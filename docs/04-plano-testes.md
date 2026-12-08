# 04 · Plano e resultados de testes

> **Arquivo gerado** por `scripts/gerar_dados.py`. Resultados **fictícios**, usados para demonstrar o processo.

## Estratégia
- **Ambiente:** homologação com cadastro fiscal representativo (ver `RQ-12` e `RQ-03`).
- **Quem executa:** Homologação (QA) executa; a área Fiscal valida o resultado esperado.
- **Cobertura:** todo requisito dentro do escopo tem ao menos um teste; a maioria dos requisitos de prioridade Alta tem mais de um cenário.
- **Critério de aceite da onda:** 100% dos testes de prioridade Alta aprovados e nenhum defeito de severidade Alta aberto.
- **Evidência:** cada teste aprovado tem um registro em `data/evidencias.csv` e uma ficha em `evidencias/`.

## Resultado consolidado (referência 07/12/2026)
- 32 testes planejados · 26 aprovados · 3 em execução · 3 planejados (Onda 4).

## Casos de teste
| ID | Req. | Cenário | Documento | Regime | Resultado esperado | Prior. | Rodada 1 | Final | Evid. |
|---|---|---|---|---|---|---|---|---|---|
| TC-001 | RQ-01 | Alíquota de teste vigente em 2026 | NF-e | Lucro Presumido | CBS 0,9% e IBS 0,1% aplicadas; valor não recolhido | Alta | Aprovado | Aprovado | EV-001 |
| TC-002 | RQ-01 | Alíquota fora da vigência não é aplicada | NF-e | Lucro Real | Parametrização rejeita vigência inicial no passado sem GMUD | Média | Aprovado | Aprovado | EV-002 |
| TC-003 | RQ-02 | NF-e de venda com grupo IBSCBS completo | NF-e | Lucro Real | XML contém grupo IBSCBS; autorizada em homologação | Alta | Aprovado | Aprovado | EV-003 |
| TC-004 | RQ-02 | NFC-e de varejo com grupo IBSCBS | NFC-e | Lucro Presumido | XML contém grupo IBSCBS; autorizada em homologação | Alta | Aprovado | Aprovado | EV-004 |
| TC-005 | RQ-02 | Ordem dos grupos no XML | NF-e | Lucro Real | Schema validado sem erro de ordem de grupos | Alta | Reprovado | Aprovado | EV-005 |
| TC-006 | RQ-03 | Produto sem cClassTrib é bloqueado | NF-e | Lucro Presumido | Cadastro não grava; mensagem orienta o preenchimento | Alta | Aprovado | Aprovado | EV-006 |
| TC-007 | RQ-03 | NCM com 7 dígitos é bloqueado | NF-e | Lucro Real | Cadastro não grava; mensagem indica NCM inválido | Média | Aprovado | Aprovado | EV-007 |
| TC-008 | RQ-03 | Carga em lote de classificação tributária | NF-e | Lucro Presumido | Itens válidos importados; inválidos listados em relatório | Média | Reprovado | Aprovado | EV-008 |
| TC-009 | RQ-04 | CT-e de frete com campos de IBS/CBS | CT-e | Lucro Real | XML válido e autorizado em homologação | Alta | Aprovado | Aprovado | EV-009 |
| TC-010 | RQ-04 | CT-e OS com campos de IBS/CBS | CT-e | Lucro Presumido | XML válido e autorizado em homologação | Média | Aprovado | Aprovado | EV-010 |
| TC-011 | RQ-05 | MDF-e com documentos vinculados | MDF-e | Lucro Real | Manifesto autorizado e encerrado sem divergência | Média | Aprovado | Aprovado | EV-011 |
| TC-012 | RQ-06 | NFS-e de serviço geral | NFS-e | Lucro Presumido | Campos de IBS/CBS preenchidos e nota autorizada | Alta | Aprovado | Aprovado | EV-012 |
| TC-013 | RQ-06 | Arredondamento de IBS/CBS na NFS-e | NFS-e | Lucro Presumido | Soma dos itens igual ao total do documento | Alta | Reprovado | Aprovado | EV-013 |
| TC-014 | RQ-07 | NFS-e de locação de bem móvel | NFS-e locação/cessão | Lucro Real | Documento autorizado com campos específicos | Média | Aprovado | Aprovado | EV-014 |
| TC-015 | RQ-07 | NFS-e de cessão de imóvel | NFS-e locação/cessão | Lucro Presumido | Documento autorizado com campos específicos | Média | Aprovado | Aprovado | EV-015 |
| TC-016 | RQ-08 | Optante do Simples não calcula alíquota em 2026 | NF-e | Simples Nacional | Nenhuma alíquota aplicada antes de 01/01/2027 | Alta | Pendente | Em execução | — |
| TC-017 | RQ-08 | Optante do Simples emite com campos em 2027 | NFC-e | Simples Nacional | Documento com campos de IBS/CBS a partir da vigência | Alta | Pendente | Em execução | — |
| TC-018 | RQ-08 | Troca de regime durante a vigência | NF-e | Simples Nacional | Parametrização usa o regime da data de emissão | Média | Pendente | Em execução | — |
| TC-019 | RQ-09 | NF-e de combustível mantém regra atual até 31/12/2026 | NF-e monofásica | Lucro Presumido | Cálculo atual preservado até a virada | Alta | Pendente | Planejado | — |
| TC-020 | RQ-09 | NF-e de combustível com novo tratamento em 2027 | NF-e monofásica | Lucro Presumido | Campos monofásicos preenchidos conforme leiaute | Média | Pendente | Planejado | — |
| TC-021 | RQ-10 | NF-e de importação com vínculo à Duimp | NF-e importação | Lucro Real | Documento referencia a Duimp e passa na validação | Média | Pendente | Planejado | — |
| TC-022 | RQ-12 | Bloqueio sem grupo IBSCBS | NF-e | Lucro Real | Transmissão bloqueada antes de ir à SEFAZ | Alta | Aprovado | Aprovado | EV-016 |
| TC-023 | RQ-12 | Bloqueio com CST ausente | NFC-e | Lucro Presumido | Transmissão bloqueada; mensagem indica o item | Alta | Aprovado | Aprovado | EV-017 |
| TC-024 | RQ-12 | Documento válido não é bloqueado | NF-e | Lucro Real | Transmissão liberada; sem falso positivo | Alta | Aprovado | Aprovado | EV-018 |
| TC-025 | RQ-13 | Alteração de alíquota gera trilha | NF-e | Lucro Real | Registro com usuário, data, valor anterior e GMUD | Alta | Aprovado | Aprovado | EV-019 |
| TC-026 | RQ-13 | Trilha não pode ser editada | NF-e | Lucro Real | Registro é somente leitura para usuários de negócio | Alta | Aprovado | Aprovado | EV-020 |
| TC-027 | RQ-14 | Devolução total de venda | NF-e | Lucro Presumido | Valores de IBS/CBS espelham a nota de origem | Alta | Reprovado | Aprovado | EV-021 |
| TC-028 | RQ-14 | Nota complementar de valor | NF-e | Lucro Real | Complemento calcula só a diferença | Média | Aprovado | Aprovado | EV-022 |
| TC-029 | RQ-15 | Guia de cadastro publicado e validado | NF-e | Lucro Presumido | Cliente piloto executa o guia sem apoio | Média | Aprovado | Aprovado | EV-023 |
| TC-030 | RQ-16 | Reavaliação após novo ato | NF-e | Lucro Real | Mudança de data gera nova análise de impacto registrada | Média | Aprovado | Aprovado | EV-024 |
| TC-031 | RQ-17 | Rollback ensaiado em homologação | NF-e | Lucro Real | Versão anterior restaurada em até o tempo previsto | Alta | Aprovado | Aprovado | EV-025 |
| TC-032 | RQ-17 | Rollback preserva dados de documentos emitidos | NF-e | Lucro Presumido | Nenhum documento autorizado é perdido ou alterado | Alta | Aprovado | Aprovado | EV-026 |

## Defeitos encontrados na Rodada 1
| ID | Descrição | Teste | Severidade | Tratamento |
|---|---|---|---|---|
| DEF-01 | Carga em lote ignorava itens sem cClassTrib em vez de listá-los | TC-008 | Média | Corrigido na Onda 1 |
| DEF-02 | Devolução recalculava IBS/CBS com alíquota vigente, não a da nota de origem | TC-027 | Alta | Corrigido na Onda 1 |
| DEF-03 | Grupo IBSCBS gerado fora da ordem do schema em NF-e com desconto | TC-005 | Alta | Corrigido por GMUD emergencial (GMUD-2026-034) |
| DEF-04 | Arredondamento por item divergia do total na NFS-e | TC-013 | Alta | Corrigido na Onda 2 (rollback da GMUD-2026-055 e reaplicação na GMUD-2026-057) |
