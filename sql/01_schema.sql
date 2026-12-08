/* =====================================================================
   01_schema.sql  ·  Modelo de dados do projeto (SQL Server / T-SQL)
   Dados 100% fictícios. Os CSVs em /data seguem estas tabelas.

   Carga (exemplo, ajuste o caminho):
     BULK INSERT dbo.clientes FROM 'C:\dados\clientes.csv'
     WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a', CODEPAGE = '65001');
   ===================================================================== */

CREATE TABLE dbo.clientes (
    cliente_id        VARCHAR(10)  NOT NULL PRIMARY KEY,
    nome              VARCHAR(80)  NOT NULL,
    segmento          VARCHAR(40)  NOT NULL,
    regime            VARCHAR(20)  NOT NULL CHECK (regime IN ('Lucro Real','Lucro Presumido','Simples Nacional')),
    uf                CHAR(2)      NOT NULL,
    versao_erp        VARCHAR(10)  NOT NULL,
    ambiente_homolog  VARCHAR(3)   NOT NULL,
    documentos        VARCHAR(200) NOT NULL          -- lista separada por ';'
);

CREATE TABLE dbo.obrigacoes (            -- uma linha por cliente x documento fiscal
    obrigacao_id      VARCHAR(10)  NOT NULL PRIMARY KEY,
    cliente_id        VARCHAR(10)  NOT NULL REFERENCES dbo.clientes(cliente_id),
    documento         VARCHAR(40)  NOT NULL,
    regime            VARCHAR(20)  NOT NULL,
    prazo_legal       DATE         NOT NULL,
    onda              VARCHAR(10)  NOT NULL,
    status            VARCHAR(20)  NOT NULL CHECK (status IN ('Concluído','Em homologação','Em desenvolvimento','Não iniciado')),
    data_golive       DATE         NULL,
    causa_atraso      VARCHAR(80)  NULL,
    dias_para_prazo   INT          NULL,             -- snapshot do gerador; as consultas recalculam
    risco             VARCHAR(12)  NULL,             -- idem
    atrasada          VARCHAR(3)   NULL              -- idem
);

CREATE TABLE dbo.produtos (
    produto_id        VARCHAR(10)  NOT NULL PRIMARY KEY,
    cliente_id        VARCHAR(10)  NOT NULL REFERENCES dbo.clientes(cliente_id),
    descricao         VARCHAR(80)  NOT NULL,
    ncm               VARCHAR(8)   NOT NULL,
    cst_ibs_cbs       VARCHAR(3)   NULL,
    cclasstrib        VARCHAR(6)   NULL,
    revisado_fiscal   CHAR(1)      NOT NULL
);

CREATE TABLE dbo.ocorrencias (
    ocorrencia_id     VARCHAR(10)  NOT NULL PRIMARY KEY,
    data              DATE         NOT NULL,
    cliente_id        VARCHAR(10)  NOT NULL REFERENCES dbo.clientes(cliente_id),
    documento         VARCHAR(40)  NOT NULL,
    tipo              VARCHAR(12)  NOT NULL,
    causa_raiz        VARCHAR(60)  NOT NULL,
    status            VARCHAR(15)  NOT NULL,
    horas_resolucao   DECIMAL(6,1) NULL
);

CREATE TABLE dbo.gmuds (
    gmud_id           VARCHAR(20)  NOT NULL PRIMARY KEY,
    onda              VARCHAR(10)  NOT NULL,
    descricao         VARCHAR(200) NOT NULL,
    tipo              VARCHAR(12)  NOT NULL CHECK (tipo IN ('Normal','Emergencial')),
    data_planejada    DATE         NOT NULL,
    data_execucao     DATE         NULL,
    resultado         VARCHAR(25)  NOT NULL,
    versao_erp        VARCHAR(10)  NOT NULL
);

CREATE TABLE dbo.requisitos (
    requisito_id      VARCHAR(8)   NOT NULL PRIMARY KEY,
    titulo            VARCHAR(120) NOT NULL,
    descricao         VARCHAR(400) NOT NULL,
    origem            VARCHAR(8)   NOT NULL CHECK (origem IN ('Norma','Interno')),
    fonte             VARCHAR(200) NOT NULL,
    prazo             DATE         NOT NULL,
    onda              VARCHAR(10)  NOT NULL,
    prioridade        VARCHAR(8)   NOT NULL,
    modulo            VARCHAR(30)  NOT NULL,
    escopo            VARCHAR(20)  NOT NULL
);

CREATE TABLE dbo.testes (
    teste_id            VARCHAR(10)  NOT NULL PRIMARY KEY,
    requisito_id        VARCHAR(8)   NOT NULL REFERENCES dbo.requisitos(requisito_id),
    cenario             VARCHAR(120) NOT NULL,
    documento           VARCHAR(40)  NOT NULL,
    regime              VARCHAR(20)  NOT NULL,
    resultado_esperado  VARCHAR(200) NOT NULL,
    prioridade          VARCHAR(8)   NOT NULL,
    data_execucao       DATE         NULL,
    resultado_rodada_1  VARCHAR(12)  NOT NULL,
    defeito             VARCHAR(10)  NULL,
    resultado_final     VARCHAR(12)  NOT NULL,
    evidencia_id        VARCHAR(10)  NULL
);
