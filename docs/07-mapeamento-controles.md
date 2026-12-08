# 07 · Mapeamento de controles

> Mapeamento de **referência** entre o que o projeto faz e os frameworks citados no portfólio. Serve para estudo e conversa;
> **não** constitui avaliação formal de conformidade nem certificação.

| Controle do projeto | O que garante | COBIT 2019 | ITIL 4 | ISO/IEC 27001:2022 |
|---|---|---|---|---|
| Classificação requisição padrão x mudança (doc. 01, seção 2) | Cada demanda segue o rito certo: catálogo ou change enablement | DSS02 Requisições e incidentes · BAI06 Mudanças de TI | Service request management · Change enablement | A.8.32 (apoio) |
| Catálogo de requisições com aprovação e SLA (doc. 09) | Pedidos padrão atendidos de forma previsível e rastreável | DSS02 | Service request management | — |
| Requisição com norma de origem e prazo legal (doc. 01) | A exigência legal é registrada e acompanhada | MEA03 Conformidade com requisitos externos | Service request management | A.5.31 Requisitos legais e regulatórios |
| Monitoramento legislativo e reavaliação (RQ-16) | O plano reage a novo ato ou adiamento | MEA03 | Continual improvement | A.5.31 |
| Análise de impacto e riscos (doc. 02 e 06) | Decisão baseada em dados e em risco | APO12 Risco | Risk management | A.5.31 (apoio) |
| GMUD com CAB e janela (doc. 05) | Mudança controlada e aprovada | BAI06 Mudanças de TI | Change enablement | A.8.32 Gestão de mudanças |
| Ondas, piloto e rollback (RQ-17) | Falha limitada e reversível | BAI07 Aceitação e transição | Release management · Deployment management | A.8.32 |
| Plano de testes com aceite (doc. 04) | Só vai a produção o que foi validado | BAI07 | Service validation and testing | A.8.29 Testes de segurança no desenvolvimento e aceitação |
| Ambiente de homologação separado | Teste sem afetar produção | BAI07 | Deployment management | A.8.31 Separação de ambientes |
| Pré-validação interna (RQ-12) | Controle preventivo antes da transmissão | BAI03 Soluções | Service validation and testing | A.8.32 (apoio) |
| Trilha de auditoria da parametrização (RQ-13) | Quem mudou o quê, quando e com qual GMUD | BAI06 · MEA02 Sistema de controle interno | Change enablement | A.8.15 Registros (logs) |
| Matriz de rastreabilidade e evidências (doc. 03) | Prova ligando norma, teste e implantação | MEA02 | Continual improvement | A.5.36 Conformidade com políticas e normas |
| Ocorrências e causa-raiz (painel, `Q6`) | Aprender com falhas e atacar a causa | DSS02 Requisições e incidentes · DSS03 Problemas | Incident management · Problem management | — |
| Comunicação e guia aos clientes (RQ-15) | Cliente sabe o que fazer e quando | DSS02 | Service request management | — |
| Lições aprendidas e melhorias | Ciclo de melhoria contínua | BAI08 Conhecimento | Continual improvement · Knowledge management | — |

## Leitura crítica

- O projeto é **forte** em mudança, conformidade e rastreabilidade, e **fraco** em segurança da informação propriamente dita (acesso, confidencialidade); esse espaço fica para outros projetos do portfólio.
- A ISO/IEC 27001 aparece aqui pelo lado de **mudança e registros**. Para o lado de **acessos**, o próximo passo natural é um projeto de gestão de acessos e segregação de funções.
- Os códigos COBIT e os controles da ISO/IEC 27001:2022 **não foram conferidos contra o texto oficial** nesta versão; confira no documento oficial antes de usá-los em auditoria.
