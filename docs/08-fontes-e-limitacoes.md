# 08 · Fontes e limitações

## O que é real e o que é fictício

| Real (consultado em 07/12/2026) | Fictício |
|---|---|
| Existência e datas do cronograma do Ato Conjunto RFB/CGIBS nº 4/2026 | Empresa fornecedora de ERP, os 52 clientes e seus regimes |
| Normas citadas: LC 214/2025, Decreto 12.955/2026 (art. 112), Resolução CGIBS 06/2026 (art. 112) | Status de implantação, datas de go-live, defeitos, testes e evidências |
| Alíquotas de teste de 2026 (CBS 0,9% e IBS 0,1%) segundo fonte secundária | Ocorrências, produtos, NCMs e classificações tributárias (ilustrativos) |
| Rejeição automática UB12-10 postergada, sem data, segundo a SEFAZ-ES | Números de GMUD, REQ e demais IDs |

## Fontes consultadas

1. **Receita Federal / Ministério da Fazenda.** Notícia "Receita Federal e Comitê Gestor do IBS publicam o cronograma de implementação dos documentos fiscais eletrônicos da Reforma Tributária do Consumo" (31/07/2026, atualizada em 26/10/2026). Fonte principal da tabela de datas e da identificação do Ato Conjunto nº 4/2026.
   `https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/julho/receita-federal-e-comite-gestor-do-ibs-publicam-o-cronograma-de-implementacao-dos-documentos-fiscais-eletronicos-da-reforma-tributaria-do-consumo`
2. **Omie (blog).** "Cronograma IBS e CBS: datas de obrigatoriedade dos documentos fiscais". Fonte **secundária** para as alíquotas de 2026 e para os artigos da LC 214/2025 (arts. 343, 346, 347 e 348).
   `https://www.omie.com.br/blog/cronograma-ibs-cbs-documentos-fiscais/`
3. **SEFAZ-ES.** Nota técnica "Reforma Tributária: atenção ao preenchimento dos campos IBS e CBS nas notas fiscais eletrônicas" (07/04/2026). Fonte do grupo IBSCBS, dos campos CST e cClassTrib e do status da regra UB12-10.
   `https://sefaz.es.gov.br/Media/Sefaz/Links/Nota%20IBS%20CBS%20Sefaz.pdf`
4. Reportagens de agências sobre o início da obrigatoriedade em 03/08/2026 e sobre o novo cronograma de 31/07/2026.

## O que **não** foi conferido

- **Texto oficial da LC 214/2025, do Decreto 12.955/2026 e da Resolução CGIBS 06/2026.** Os artigos aparecem como citados nas fontes acima. Confirme no texto oficial antes de usar fora de um portfólio.
- **Notas técnicas do leiaute (NT) e nomes completos de campos.** Só o grupo IBSCBS, o CST de IBS/CBS e o cClassTrib foram confirmados; o projeto evita citar números de NT e nomes de campos que não foram verificados.
- **Regras de rejeição em vigor hoje.** Uma fonte secundária diz que a SEFAZ rejeita automaticamente; a nota da SEFAZ-ES (abril/2026) diz que a regra foi postergada sem data. As duas não foram reconciliadas; o projeto assume o cenário mais cauteloso (rejeição possível) e protege o cliente por pré-validação.
- **Tratamento diferenciado por regime dentro da Onda 1.** A tabela oficial consultada traz uma única linha para o Simples Nacional (01/01/2027) e não separa Lucro Real de Presumido; o projeto aplica exatamente isso.
- **Programa de conformidade de 2026.** O ato prevê um programa de caráter orientador e prazo adicional de regularização para cooperativos; o projeto não modela esse prazo.
- **Datas depois de 07/12/2026.** O calendário pode mudar. Releia a fonte 1 antes de reutilizar este material.

## Limitações técnicas

- **SQL.** As consultas estão em T-SQL (SQL Server). A validação automática as executa em **SQLite** por tradução mecânica (`LEN` → `LENGTH`, `DATEDIFF`); elas **não foram executadas em SQL Server** nesta construção. O `01_schema.sql` também não foi executado.
- **BPMN.** Os arquivos `.bpmn` foram gerados por script com Diagram Interchange, validados como XML e conferidos quanto a fluxos e posições; a imagem SVG foi renderizada e revisada visualmente. **Não foram abertos no Bizagi Modeler** nesta construção; se algo importar torto, ajuste as posições no Bizagi.
- **Painel.** Funciona abrindo `dashboard/index.html` em qualquer navegador (não usa servidor nem biblioteca externa). Testado em Chrome nos temas claro e escuro.
- **Dados sintéticos** foram gerados por `scripts/gerar_dados.py` com semente fixa; mudar a semente muda os números dos documentos e o `validar.py` indicará o que precisa ser atualizado.

## Aviso

Este material é **demonstração de governança de TI e ITSM**, não consultoria tributária nem parecer jurídico. Qualquer decisão fiscal real deve usar a legislação oficial e a orientação de profissional habilitado.
