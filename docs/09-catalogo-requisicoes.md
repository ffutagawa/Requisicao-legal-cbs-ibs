# 09 · Catálogo de requisições relacionadas à adequação CBS/IBS

> Catálogo **fictício**. SLAs e aprovadores são **valores de exemplo** a calibrar por operação.

Enquanto a adequação do ERP é uma **mudança** (ver [01, seção 2](01-ficha-requisicao.md)), os pedidos que os clientes fazem durante a adequação são **requisições de serviço padrão**: têm fluxo, aprovador e prazo definidos de antemão.

## 1. Itens do catálogo

| Código | Item | Aprovação | SLA (exemplo) | O que acontece | Relação com a adequação |
|---|---|---|---|---|---|
| RC-01 | Carga em lote de classificação tributária (CST e cClassTrib) | Fiscal do cliente | 2 dias úteis | Valida o arquivo, executa a carga e devolve relatório de itens inválidos | Atua sobre a maior causa de ocorrências (RQ-03, consulta `Q1`) |
| RC-02 | Relatório de produtos pendentes de classificação | Não precisa | 4 horas | Executa a consulta `Q1` para o cliente | Dá visibilidade antes da onda |
| RC-03 | Ambiente de homologação para teste da onda | Gestor da conta | 3 dias úteis | Provisiona o ambiente, carrega dados e entrega o roteiro | Reduz o risco R05 (cliente sem homologação) |
| RC-04 | Teste assistido de emissão | Não precisa | Agendamento em 2 dias úteis | Analista acompanha a emissão de documentos de teste | Alternativa para clientes sem ambiente de homologação |
| RC-05 | Guia de cadastro e dúvida sobre a onda | Não precisa | 1 dia útil | Responde pelo guia e pela base de conhecimento | RQ-15 |
| RC-06 | Correção de vigência ou regime cadastral dentro de faixa pré-aprovada | Fiscal do cliente | 1 dia útil | Ajusta o dado, com registro na trilha de auditoria | RQ-13 |

## 2. O que **não** é requisição padrão (vira mudança)

| Pedido | Por quê | Caminho |
|---|---|---|
| A própria adequação do ERP à CBS/IBS | Desenvolvimento, nova versão e risco alto | RFC e GMUD por onda |
| Alteração de alíquota ou regra fora da faixa pré-aprovada | Impacto fiscal; exige análise | RFC normal |
| Correção urgente de defeito em produção | Mudança emergencial | GMUD emergencial |

## 3. Fluxo padrão de atendimento (para os itens RC-xx)

1. **Registrar** a requisição pelo canal do Service Desk, com cliente, documento e onda.
2. **Validar** o pedido (dados completos, item do catálogo correto).
3. **Aprovar**, se o item exigir (aprovador da tabela acima).
4. **Atender** conforme o roteiro do item.
5. **Confirmar** com o solicitante e **fechar**.
6. **Registrar** o vínculo com a requisição pai (REQ-2026-0142) para o acompanhamento por onda.

## 4. Indicadores sugeridos

| Indicador | Para quê |
|---|---|
| % de requisições atendidas dentro do SLA, por item | Ver se o catálogo é cumprível |
| Tempo médio de atendimento, por item | Achar gargalos |
| Requisições por onda e por cliente | Prever a carga antes da virada |
| % de requisições reabertas | Qualidade do atendimento |
| Itens RC-01 por cliente x produtos pendentes (`Q1`) | Ver se a carga de classificação está reduzindo o risco R02 |

Os dados fictícios deste repositório **não** incluem registros de requisições de catálogo; os indicadores acima são a proposta de medição para um piloto.
