# 03 · Matriz de rastreabilidade

> **Arquivo gerado** por `scripts/gerar_dados.py`. Não edite à mão: altere o script e gere de novo.

Cada linha liga a **norma** (ou controle interno) ao **requisito**, aos **testes** que o comprovam e à **GMUD** que o implanta.
A cobertura é verificada automaticamente por `scripts/validar.py` (todo requisito dentro do escopo precisa de ao menos um teste;
todo teste concluído precisa de evidência).

| Requisito | Título | Origem | Fonte | Prazo | Onda | Testes | GMUD |
|---|---|---|---|---|---|---|---|
| RQ-01 | Parametrizar alíquotas de teste de 2026 | Norma | LC 214/2025 arts. 343, 346 e 348 §1º | 03/08/2026 | Onda 1 | TC-001, TC-002 | GMUD-2026-031 |
| RQ-02 | Informar IBS/CBS em NF-e e NFC-e | Norma | Ato Conjunto RFB/CGIBS nº 4/2026; Decreto 12.955/2026 art. 112; Res. CGIBS 06/2026 art. 112 | 03/08/2026 | Onda 1 | TC-003, TC-004, TC-005 | GMUD-2026-031 |
| RQ-03 | Cadastro de produto com CST IBS/CBS e cClassTrib | Norma | Leiaute NF-e/NFC-e (nota SEFAZ-ES de 07/04/2026) | 03/08/2026 | Onda 1 | TC-006, TC-007, TC-008 | GMUD-2026-031 |
| RQ-04 | Adequar CT-e e CT-e OS | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 03/08/2026 | Onda 1 | TC-009, TC-010 | GMUD-2026-031 |
| RQ-05 | Adequar MDF-e | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 03/08/2026 | Onda 1 | TC-011 | GMUD-2026-031 |
| RQ-06 | Adequar NFS-e (serviços gerais) | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 01/10/2026 | Onda 2 | TC-012, TC-013 | GMUD-2026-052 |
| RQ-07 | Adequar NFS-e de locação e cessão | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 01/12/2026 | Onda 3 | TC-014, TC-015 | GMUD-2026-071 |
| RQ-08 | Documentos do Simples Nacional | Norma | Ato Conjunto RFB/CGIBS nº 4/2026; LC 214/2025 art. 348, III, c | 01/01/2027 | Onda 4 | TC-016, TC-017, TC-018 | GMUD-2026-078 |
| RQ-09 | NF-e com tributação monofásica | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 01/01/2027 | Onda 4 | TC-019, TC-020 | GMUD-2026-078 |
| RQ-10 | NF-e na importação | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 | 01/01/2027 | Onda 4 | TC-021 | GMUD-2026-078 |
| RQ-11 | Apoio à DeRE (eventos) | Norma | Ato Conjunto RFB/CGIBS nº 4/2026 (1ª fase 01/10/2026; 2ª 15/11/2026; 3ª 01/01/2027) | 01/10/2026 | Backlog | — | — |
| RQ-12 | Pré-validação interna antes da transmissão | Interno | COBIT 2019 BAI06; ISO/IEC 27001:2022 A.8.32 | 25/07/2026 | Onda 1 | TC-022, TC-023, TC-024 | GMUD-2026-031 |
| RQ-13 | Trilha de auditoria da parametrização fiscal | Interno | COBIT 2019 BAI06 e MEA03; ISO/IEC 27001:2022 A.8.15 | 25/07/2026 | Onda 1 | TC-025, TC-026 | GMUD-2026-031 |
| RQ-14 | Coerência em devoluções e notas complementares | Interno | Derivado do leiaute; validar com a área Fiscal | 03/08/2026 | Onda 1 | TC-027, TC-028 | GMUD-2026-031 |
| RQ-15 | Comunicação e orientação aos clientes | Interno | ITIL 4 – Service Request Management | 20/07/2026 | Onda 1 | TC-029 | GMUD-2026-031 |
| RQ-16 | Monitoramento legislativo e reavaliação do cronograma | Interno | COBIT 2019 MEA03 | 20/07/2026 | Onda 1 | TC-030 | GMUD-2026-031 |
| RQ-17 | Plano de rollback testado antes de cada onda | Interno | COBIT 2019 BAI06; ITIL 4 – Change Enablement | 20/07/2026 | Onda 1 | TC-031, TC-032 | GMUD-2026-031 |

**Leitura rápida**
- Requisitos de origem **Norma** vêm do Ato Conjunto RFB/CGIBS nº 4/2026, do Decreto 12.955/2026, da Resolução CGIBS 06/2026 e da LC 214/2025.
- Requisitos **Interno** são controles que a sustentação decidiu criar para reduzir risco (mapeados a COBIT 2019, ISO/IEC 27001 e ITIL 4).
- `RQ-11` está em **backlog** e não entra na cobertura.
- Os artigos da LC 214/2025 citados foram conferidos em fonte secundária (veja `08-fontes-e-limitacoes.md`); confirme no texto oficial antes de usar fora de um portfólio.
