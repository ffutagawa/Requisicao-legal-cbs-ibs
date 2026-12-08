# 01 · Ficha da requisição de exigência legal

> Caso **fictício** para demonstrar como uma exigência legal entra no processo de ITSM como **requisição**, é **classificada como mudança normal (RFC)** e acompanhada até a implantação.
> Normas e prazos são reais e foram consultados em 07/12/2026 (ver [08 · Fontes e limitações](08-fontes-e-limitacoes.md)).

## 1. Identificação

| Campo | Conteúdo |
|---|---|
| **ID** | REQ-2026-0142 (fictício) |
| **Tipo** | Requisição (demanda de origem legal), **classificada como mudança normal (RFC)** em 16/06/2026 |
| **Título** | Adequar o ERP à CBS e ao IBS nos documentos fiscais eletrônicos |
| **Solicitante** | Área Fiscal (NovaGestão ERP, fornecedora fictícia) |
| **Aberta em** | 15/06/2026 |
| **Última revisão** | 31/07/2026 (novo cronograma) e 07/12/2026 (reavaliação para a Onda 4) |
| **Prioridade** | Alta · prazo legal inegociável |
| **Dono do serviço** | Gerente de Sustentação do ERP |
| **Clientes afetados** | 52 clientes fictícios, 103 obrigações (cliente × documento) |
| **Categoria de risco** | Conformidade fiscal · impacto financeiro e legal para o cliente |

## 2. Requisição ou mudança? A decisão de classificação

No ITIL 4, uma **requisição de serviço** é um pedido padronizado, de baixo risco e já pré-autorizado. Esta demanda chegou ao Service Desk como requisição, mas **não cumpre os critérios** de requisição padrão e foi reclassificada:

| Critério de requisição padrão | Esta demanda | Resultado |
|---|---|---|
| Procedimento documentado e repetível | Exige desenvolvimento e novos campos nos documentos | Não atende |
| Baixo risco e baixo custo | Impacto fiscal e financeiro em 52 clientes | Não atende |
| Pré-autorizada (aprovador e fluxo já definidos) | Exige avaliação do CAB e GMUD por onda | Não atende |
| Não altera código nem configuração fora de faixa pré-aprovada | Nova versão do ERP e nova parametrização | Não atende |
| Escopo e prazo conhecidos | Prazo legal sim; escopo muda a cada novo ato | Parcial |

**Decisão:** mudança normal (RFC), tratada em *change enablement*. A requisição original permanece como "pai" e mostra o status ao solicitante; cada onda tem uma GMUD.

**O que continua sendo requisição de serviço:** os pedidos "filhos" que os clientes fazem durante a adequação (carga de classificação, ambiente de homologação, teste assistido, guia de cadastro). Eles seguem o fluxo padrão do [catálogo de requisições](09-catalogo-requisicoes.md).

## 3. Origem legal

| Norma | O que determina | Uso neste projeto |
|---|---|---|
| Lei Complementar 214/2025 | Institui as regras de IBS e CBS. Em 2026 as alíquotas são de teste (CBS 0,9% e IBS 0,1%) e o recolhimento é dispensado a quem cumpre as obrigações acessórias; para optantes do Simples Nacional, a LC afasta as alíquotas em 2026 | RQ-01, RQ-08 |
| Decreto 12.955/2026, art. 112 | Regulamento da CBS: base do cronograma dos documentos fiscais | RQ-02 |
| Resolução CGIBS 06/2026, art. 112 | Regulamento do IBS: mesma base | RQ-02 |
| **Ato Conjunto RFB/CGIBS nº 4, de 30/07/2026** | Cronograma de obrigatoriedade por documento fiscal | RQ-02 a RQ-10 |

Detalhe das fontes, do que foi conferido e do que **não** foi: [08 · Fontes e limitações](08-fontes-e-limitacoes.md).

## 4. Descrição da demanda

A legislação passa a exigir que os documentos fiscais eletrônicos informem IBS e CBS. O ERP precisa:

1. Guardar a classificação tributária no cadastro do produto (CST de IBS/CBS e cClassTrib).
2. Calcular e informar IBS e CBS no documento, conforme o leiaute vigente de cada modelo.
3. Respeitar a data de exigência de cada documento e de cada regime (o Simples Nacional entra em 01/01/2027).
4. Impedir a transmissão de documento incompleto (controle preventivo).
5. Registrar quem mudou a parametrização fiscal, quando e com qual GMUD.

## 5. Datas que governam o plano

| Onda | Início da exigência | Documentos (resumo) |
|---|---|---|
| Onda 1 | 03/08/2026 | NF-e, NFC-e, CT-e, CT-e OS, MDF-e e demais modelos de transporte e energia |
| Onda 2 | 01/10/2026 | NFS-e (serviços gerais), NFCom, DIR e DeRE 1ª fase |
| Onda 3 | 01/12/2026 | NFS-e de serviços específicos (locação e cessão, entre outros), NF-e ABI, NFGas, NFAg |
| Onda 4 | 01/01/2027 | **Documentos do Simples Nacional**, NF-e de importação, Duimp, NF-e monofásica (combustíveis), DeRE 3ª fase |

Fonte: Ato Conjunto RFB/CGIBS nº 4/2026 (tabela publicada pela Receita/Fazenda). Os leiautes têm "expectativa de entrega" e podem sofrer ajuste.

## 6. Escopo

**Dentro:** NF-e, NFC-e, CT-e, MDF-e, NFS-e (gerais e locação/cessão), NF-e monofásica e NF-e de importação; cadastro de produto; parametrização fiscal; pré-validação; trilha de auditoria.

**Fora (backlog):** eventos da DeRE (RQ-11), tratamento de créditos nas notas de entrada, apuração e recolhimento. Estão fora desta versão; entram como nova requisição.

## 7. Critérios de aceite

- Todos os requisitos dentro do escopo com ao menos um teste **aprovado** e evidência anexada.
- Nenhum defeito de severidade Alta aberto.
- GMUD aprovada pelo CAB, com plano de rollback ensaiado.
- Primeiras notas da onda validadas em produção.
- Matriz de rastreabilidade atualizada ([03](03-matriz-rastreabilidade.md)).

## 8. Aprovações

| Papel | Nome | Data |
|---|---|---|
| Solicitante (Fiscal) | _(fictício)_ | 15/06/2026 |
| Gerente de Sustentação | _(fictício)_ | 16/06/2026 |
| CAB | _(fictício)_ | ata de cada GMUD ([05](05-gmud-implantacao-rollback.md)) |

## 9. Histórico

| Data | Evento |
|---|---|
| 15/06/2026 | Requisição aberta pelo Fiscal; análise de impacto inicial |
| 16/06/2026 | Triagem: não atende aos critérios de requisição padrão; classificada como mudança normal (RFC) |
| 25/07/2026 | GMUD-2026-031 · Onda 1 implantada |
| 31/07/2026 | Novo cronograma divulgado (Ato Conjunto nº 4); reavaliação disparada pelo RQ-16 e Ondas 2 a 4 reprogramadas |
| 26/09/2026 | GMUD-2026-052 · Onda 2 (NFS-e) |
| 10/10/2026 | GMUD-2026-055 · **rollback** por defeito de arredondamento (DEF-04) |
| 17/10/2026 | GMUD-2026-057 · ajuste reaplicado com sucesso |
| 28/11/2026 | GMUD-2026-071 · Onda 3 |
| 07/12/2026 | Reavaliação para a Onda 4: 28 obrigações abertas, 10 em risco crítico no total da carteira |
| 19/12/2026 | GMUD-2026-078 · Onda 4 **planejada** |
