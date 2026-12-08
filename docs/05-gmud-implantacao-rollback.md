# 05 · GMUD da Onda 4: plano de implantação e rollback

> GMUD **fictícia**, preenchida como modelo. Limites numéricos (percentuais, tempos) são **valores de exemplo** a calibrar por cada operação.

## 1. Identificação

| Campo | Conteúdo |
|---|---|
| **GMUD** | GMUD-2026-078 |
| **Requisição de origem** | REQ-2026-0142 (adequação CBS/IBS) |
| **Tipo** | Normal (passa pelo CAB) |
| **Onda** | Onda 4 · exigência a partir de 01/01/2027 |
| **Versão do ERP** | 8.8 (fictícia) |
| **Reunião do CAB** | segunda-feira, 14/12/2026 |
| **Janela de implantação** | sábado, 19/12/2026 |
| **Status em 07/12/2026** | Planejada · testes da Onda 4: 3 em execução, 3 planejados |

## 2. O que muda

- Documentos de **optantes do Simples Nacional** passam a informar IBS e CBS a partir de 01/01/2027 (RQ-08).
- **NF-e monofásica** (combustíveis): regras atuais seguem até 31/12/2026; novo tratamento em 01/01/2027 (RQ-09).
- **NF-e de importação** com vínculo à Duimp (RQ-10).
- Alcance: **28 obrigações abertas em 18 clientes**, sendo 25 de optantes do Simples.

## 3. Pré-condições para o CAB aprovar

| # | Condição | Evidência |
|---|---|---|
| 1 | 100% dos testes de prioridade Alta da Onda 4 aprovados | `data/testes.csv` (prioridade Alta: TC-016, TC-017 e TC-019) |
| 2 | Nenhum defeito de severidade Alta aberto | `data/defeitos.csv` |
| 3 | Produtos pendentes dos clientes da onda tratados ou com plano | consulta `Q1` |
| 4 | Rollback ensaiado em homologação com a versão 8.8 | TC-031 e TC-032 (já aprovados na Onda 1; reexecutar) |
| 5 | Cliente piloto definido e avisado | comunicação RQ-15 |
| 6 | Plantão de virada combinado (01/01 é feriado) | escala da Sustentação |

## 4. Estratégia de implantação

1. **Sábado 19/12:** publicar a versão 8.8 no ambiente do **cliente piloto** (um optante do Simples com ambiente de homologação).
2. **Segunda 21/12:** validar as primeiras notas do piloto em produção (critério na seção 6).
3. **21/12 a 30/12:** ondas internas de clientes em lotes, começando pelos de menor volume de documentos e pelos que já concluíram a limpeza do cadastro.
4. **Até 30/12:** clientes sem ambiente de homologação recebem roteiro de teste assistido.
5. **Quinta 31/12:** congelamento; apenas correção emergencial.
6. **Sexta 01/01:** plantão para a primeira emissão sob a nova regra.

## 5. Plano de rollback

| Item | Definição |
|---|---|
| **Gatilho** | Qualquer um: (a) documentos autorizados com erro sistêmico de cálculo; (b) mais de 2% das notas do piloto bloqueadas pela pré-validação sem causa de cadastro; (c) falha de transmissão persistente por mais de 30 minutos |
| **Decisão** | Gerente de Sustentação, com o dono do serviço e a área Fiscal; registra em ata |
| **Tempo máximo de execução** | 60 minutos a partir da decisão |
| **Passos** | 1) suspender emissão no cliente; 2) restaurar a versão anterior do ERP; 3) restaurar a parametrização fiscal da data da cópia; 4) validar uma nota de teste; 5) liberar a emissão; 6) comunicar o cliente |
| **Dados** | Documentos já autorizados **não** são alterados nem apagados; só a versão e a parametrização retornam |
| **Pós-rollback** | Abrir registro de **problema** para causa-raiz; replanejar a onda com nova GMUD |
| **Precedente** | GMUD-2026-055 (10/10/2026) foi revertida por defeito de arredondamento e reaplicada em GMUD-2026-057 |

## 6. Critério de sucesso do piloto

- 100% das notas emitidas nas primeiras 24 horas autorizadas ou bloqueadas apenas por motivo de cadastro já listado.
- Nenhuma divergência entre soma de itens e total do documento.
- Nenhum chamado de severidade Alta aberto pelo cliente.

## 7. Comunicação

| Quando | Para quem | Conteúdo |
|---|---|---|
| 08/12 | Clientes da onda | Guia de cadastro, janela de homologação e prazo |
| 14/12 | CAB | Pedido de aprovação com evidências |
| 15/12 | Clientes da onda | Data da implantação e do plantão |
| 19/12 e 21/12 | Fiscal e Sustentação | Resultado do piloto |
| 30/12 | Todos | Congelamento e canal de plantão |

## 8. Riscos específicos

Ver [06 · Riscos e RACI](06-riscos-raci.md): R04 (concentração de clientes em 25 dias), R05 (sem homologação) e R10 (virada de ano).

## 9. Resultado e encerramento _(preencher após a execução)_

| Campo | Valor |
|---|---|
| Resultado | _(Sucesso / Sucesso com ressalvas / Rollback)_ |
| Início e fim reais | |
| Incidentes abertos | |
| Evidências anexadas | |
| Lições aprendidas | |
