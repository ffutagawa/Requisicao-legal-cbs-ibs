/* =====================================================================
   02_consultas.sql  ·  Consultas de apoio à adequação CBS/IBS
   Dialeto: T-SQL (SQL Server). Dados fictícios.

   Cada bloco começa com "-- @id" e "-- @esperado" (lido por scripts/validar.py,
   que executa uma tradução mecânica para SQLite e confere o resultado).

   Data de referência: a CTE `ref` fixa 2026-12-07 para o exemplo ser reproduzível.
   Em produção, troque por:  SELECT CAST(GETDATE() AS DATE) AS d
   ===================================================================== */


-- @id: Q1
-- @esperado: lista de produtos sem CST ou sem cClassTrib (controle preventivo do cadastro, RQ-03)
-- Quando usar: antes de cada onda e semanalmente até a virada; o resultado vira lista de tarefas para o Fiscal.
SELECT  p.cliente_id,
        c.nome,
        COUNT(*)                                                        AS produtos_pendentes,
        SUM(CASE WHEN COALESCE(p.cst_ibs_cbs,'') = '' THEN 1 ELSE 0 END) AS sem_cst,
        SUM(CASE WHEN COALESCE(p.cclasstrib,'')  = '' THEN 1 ELSE 0 END) AS sem_cclasstrib
FROM    produtos p
JOIN    clientes c ON c.cliente_id = p.cliente_id
WHERE   COALESCE(p.cst_ibs_cbs,'') = '' OR COALESCE(p.cclasstrib,'') = ''
GROUP BY p.cliente_id, c.nome
ORDER BY produtos_pendentes DESC, p.cliente_id;


-- @id: Q2
-- @esperado: produtos com NCM fora do padrão de 8 dígitos
SELECT  p.produto_id, p.cliente_id, p.descricao, p.ncm, LEN(p.ncm) AS digitos
FROM    produtos p
WHERE   LEN(p.ncm) <> 8
ORDER BY p.cliente_id, p.produto_id;


-- @id: Q3
-- @esperado: classificação de risco por obrigação (mesma regra de docs/02-analise-impacto.md)
-- Regra: vencida e não concluída = Crítico; não iniciado com até 45 dias = Crítico;
--        em desenvolvimento com até 30 dias = Alto; demais abertos = Médio.
WITH ref AS (SELECT '2026-12-07' AS d)
SELECT  o.obrigacao_id, o.cliente_id, o.documento, o.regime, o.onda, o.status, o.prazo_legal,
        DATEDIFF(day, ref.d, o.prazo_legal) AS dias_para_prazo,
        CASE
            WHEN o.status = 'Concluído'                                                         THEN 'Concluído'
            WHEN DATEDIFF(day, ref.d, o.prazo_legal) < 0                                        THEN 'Crítico'
            WHEN o.status = 'Não iniciado'       AND DATEDIFF(day, ref.d, o.prazo_legal) <= 45  THEN 'Crítico'
            WHEN o.status = 'Em desenvolvimento' AND DATEDIFF(day, ref.d, o.prazo_legal) <= 30  THEN 'Alto'
            ELSE 'Médio'
        END AS risco
FROM    obrigacoes o
CROSS JOIN ref
ORDER BY o.obrigacao_id;


-- @id: Q4
-- @esperado: 0 linhas (integridade: prazo cadastrado deve respeitar a regra do Ato Conjunto nº 4/2026)
-- Regra: Simples Nacional = 01/01/2027 para qualquer documento; demais regimes seguem a tabela por documento.
SELECT  o.obrigacao_id, o.cliente_id, o.documento, o.regime, o.prazo_legal AS prazo_cadastrado,
        CASE
            WHEN o.regime = 'Simples Nacional'                                  THEN '2027-01-01'
            WHEN o.documento IN ('NF-e','NFC-e','CT-e','MDF-e')                 THEN '2026-08-03'
            WHEN o.documento = 'NFS-e'                                          THEN '2026-10-01'
            WHEN o.documento = 'NFS-e locação/cessão'                           THEN '2026-12-01'
            WHEN o.documento IN ('NF-e monofásica','NF-e importação')           THEN '2027-01-01'
        END AS prazo_esperado
FROM    obrigacoes o
WHERE   o.prazo_legal <> CASE
            WHEN o.regime = 'Simples Nacional'                                  THEN '2027-01-01'
            WHEN o.documento IN ('NF-e','NFC-e','CT-e','MDF-e')                 THEN '2026-08-03'
            WHEN o.documento = 'NFS-e'                                          THEN '2026-10-01'
            WHEN o.documento = 'NFS-e locação/cessão'                           THEN '2026-12-01'
            WHEN o.documento IN ('NF-e monofásica','NF-e importação')           THEN '2027-01-01'
        END;


-- @id: Q5
-- @esperado: fila de ação da Onda 4 (não iniciados primeiro, depois em desenvolvimento)
SELECT  o.cliente_id, c.nome, o.documento, o.regime, o.status, c.ambiente_homolog
FROM    obrigacoes o
JOIN    clientes c ON c.cliente_id = o.cliente_id
WHERE   o.onda = 'Onda 4' AND o.status <> 'Concluído'
ORDER BY CASE o.status WHEN 'Não iniciado' THEN 1 WHEN 'Em desenvolvimento' THEN 2 ELSE 3 END,
         o.cliente_id, o.documento;


-- @id: Q6
-- @esperado: Pareto das causas-raiz das ocorrências (ordem decrescente, % acumulado)
WITH base AS (
    SELECT causa_raiz, COUNT(*) AS qtd FROM ocorrencias GROUP BY causa_raiz
)
SELECT  causa_raiz,
        qtd,
        ROUND(100.0 * qtd / SUM(qtd) OVER (), 1)                                              AS pct,
        ROUND(100.0 * SUM(qtd) OVER (ORDER BY qtd DESC, causa_raiz) / SUM(qtd) OVER (), 1)    AS pct_acumulado
FROM    base
ORDER BY qtd DESC, causa_raiz;


-- @id: Q7
-- @esperado: 0 linhas (todo requisito dentro do escopo e já exigível deve ter teste aprovado)
-- Requisitos da Onda 4 aparecem aqui até o fim dos testes: use como lista de pendências.
SELECT  r.requisito_id, r.titulo, r.onda,
        SUM(CASE WHEN t.resultado_final = 'Aprovado' THEN 1 ELSE 0 END) AS testes_aprovados,
        COUNT(t.teste_id)                                              AS testes_total
FROM    requisitos r
LEFT JOIN testes t ON t.requisito_id = r.requisito_id
WHERE   r.escopo = 'Dentro' AND r.onda <> 'Onda 4'
GROUP BY r.requisito_id, r.titulo, r.onda
HAVING  SUM(CASE WHEN t.resultado_final = 'Aprovado' THEN 1 ELSE 0 END) = 0
ORDER BY r.requisito_id;


-- @id: Q8
-- @esperado: 0 linhas (teste aprovado sem evidência registrada)
SELECT  t.teste_id, t.requisito_id, t.resultado_final
FROM    testes t
WHERE   t.resultado_final = 'Aprovado' AND COALESCE(t.evidencia_id,'') = '';


-- @id: Q9
-- @esperado: atraso de entrega por onda (obrigações concluídas após o prazo legal)
SELECT  o.onda,
        COUNT(*)                                                                        AS concluidas,
        SUM(CASE WHEN o.data_golive > o.prazo_legal THEN 1 ELSE 0 END)                  AS fora_do_prazo,
        ROUND(100.0 * SUM(CASE WHEN o.data_golive > o.prazo_legal THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_fora_do_prazo,
        MAX(DATEDIFF(day, o.prazo_legal, o.data_golive))                                AS maior_atraso_dias
FROM    obrigacoes o
WHERE   o.status = 'Concluído'
GROUP BY o.onda
ORDER BY o.onda;


-- @id: Q10
-- @esperado: resultado das GMUDs por tipo (taxa de sucesso e rollbacks)
SELECT  g.tipo,
        COUNT(*)                                                        AS gmuds,
        SUM(CASE WHEN g.resultado LIKE 'Sucesso%' THEN 1 ELSE 0 END)    AS com_sucesso,
        SUM(CASE WHEN g.resultado = 'Rollback'    THEN 1 ELSE 0 END)    AS rollbacks,
        SUM(CASE WHEN g.resultado = 'Planejada'   THEN 1 ELSE 0 END)    AS planejadas
FROM    gmuds g
GROUP BY g.tipo
ORDER BY g.tipo;
