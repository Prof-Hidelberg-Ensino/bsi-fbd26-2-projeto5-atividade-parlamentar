-- ============================================================================
-- PROJETO: Modelagem Relacional e Análise Integrada da Câmara dos Deputados (2023–2026)
-- DISCIPLINA: Fundamentos de Banco de Dados (FBD) - UAST / UFRPE
-- ETAPA: 2VA - Fase 01: Modelo Lógico-Relacional e DDL Unificado
-- SUBTEMA: Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados
-- ============================================================================
--
-- O esquema abaixo implementa as 15 tabelas definidas no modelo conceitual
-- da Fase 01 da 2VA (DER):
--   - 9 Entidades Fortes: Deputado, Partido, Fornecedor, Despesa, Proposicao,
--                         Orgao, Evento, Teto_CEAP, Periodo_Recesso.
--   - 2 Entidades Fracas: Mandato, Filiacao_Partidaria.
--   - 4 Entidades Associativas: Presenca_Evento, Membro_Orgao, Evento_Orgao, Autoria.

-- O CONTEUDO DOS COMENTÁRIO ESCRITOS ABAIXO FOI ESCRITO POR INTELIGÊNCIA ARTIFICIAL,
-- SEGUINDO A SUJESTÃO DO PROFESSOR DE REVISAR OS DADOS BRUTOS, E REVISTO POR: Guilherme, (adicione seu nome se você revisou).
--
-- INCONSISTÊNCIAS DOS DADOS BRUTOS IDENTIFICADAS E TRATADAS NO ESQUEMA:
-- 1. Deputado.cpf: O cadastro geral (7.889 deputados) não possui CPF. Apenas os
--    647 deputados da 57ª legislatura têm CPF no complemento. Por isso, a coluna
--    `cpf` DEVE SER NULA (NULL). Restrição UNIQUE só se aplica a valores não nulos.
-- 2. Despesa.idDocumento: 29.854 registros nulos e 39.414 repetições no dado bruto.
--    Adota-se chave primária substituta autoincremental (`idDespesa`).
-- 3. Despesa.dataEmissao: 27.911 despesas não possuem data de emissão no dado bruto;
--    a coluna DEVE SER NULA (NULL).
-- 4. Despesa.idDeputado (FK): 3.259 despesas de lideranças não têm CPF e outras são
--    de parlamentares de legislaturas anteriores sem cadastro no complemento.
--    A chave estrangeira DEVE SER NULA (NULL).
-- 5. Despesa.cnpjCPF (FK): 153.460 despesas (passagens aéreas, auxílio-moradia) não
--    têm CNPJ/CPF de fornecedor. A chave estrangeira DEVE SER NULA (NULL).
-- 6. Despesa.valorLiquido: 30.318 valores são negativos (restituições/estornos/glosas).
--    NÃO DEVE haver CHECK (valorLiquido >= 0).
-- 7. Proposicao.idSituacao e descricaoSituacao: 153.679 proposições (55,7% da base)
--    têm situação nula nos dados brutos. DEVEM SER NULAS (NULL).
-- 8. Proposicao.ementa: 8.527 proposições têm ementa vazia. DEVE SER NULA (NULL).
-- 9. Orgao.sigla: 2 órgãos não possuem sigla nos dados brutos. DEVE SER NULA (NULL).
-- 10. Evento.dataHoraFim: 1.619 eventos têm data de término em aberto. DEVE SER NULA (NULL).
-- 11. Mandato.dataFim e Filiacao_Partidaria.dataFim: Mandatos e filiações ativos
--     não possuem data final (519 mandatos e 647 filiações em aberto). DEVEM SER NULAS.
-- 12. Membro_Orgao.dataFim: 3.157 membros com participação em aberto. DEVE SER NULA.
-- 13. Chaves Estrangeiras Órfãs: Nos dados brutos, ocorrem referências a eventos,
--     órgãos e proposições inexistentes (1.665 presenças órfãs, 24 eventos órfãos em
--     Evento_Orgao, 105 órgãos órfãos em Evento_Orgao e 1.471 autorias órfãs). O DDL
--     impõe FOREIGN KEY estrita, exigindo que a carga descarte ou trate os órfãos.
-- 14. Autoria com Autores Institucionais: 44.090 registros em proposicoesAutores são de
--     órgãos (Senado, Executivo) e não de deputados. O modelo associa Proposicao a
--     Deputado; registros institucionais não entram em Autoria.
-- ============================================================================

DROP TABLE IF EXISTS autoria CASCADE;
DROP TABLE IF EXISTS evento_Orgao CASCADE;
DROP TABLE IF EXISTS membro_Orgao CASCADE;
DROP TABLE IF EXISTS presenca_Evento CASCADE;
DROP TABLE IF EXISTS filiacao_Partidaria CASCADE;
DROP TABLE IF EXISTS mandato CASCADE;
DROP TABLE IF EXISTS despesa CASCADE;
DROP TABLE IF EXISTS fornecedor CASCADE;
DROP TABLE IF EXISTS partido CASCADE;
DROP TABLE IF EXISTS deputado CASCADE;
DROP TABLE IF EXISTS proposicao CASCADE;
DROP TABLE IF EXISTS evento CASCADE;
DROP TABLE IF EXISTS orgao CASCADE;
DROP TABLE IF EXISTS periodo_recesso CASCADE;
DROP TABLE IF EXISTS teto_ceap CASCADE;

-- 1.1. Deputado
CREATE TABLE deputado (
    idDeputado      INTEGER         NOT NULL,
    nome            VARCHAR(150)    NOT NULL,
    nomeCivil       VARCHAR(255)    NULL,
    cpf             VARCHAR(11)     NULL,
    CONSTRAINT pk_deputado PRIMARY KEY (idDeputado),
    CONSTRAINT unq_deputado_cpf UNIQUE (cpf),
    CONSTRAINT chk_deputado_cpf_length CHECK (cpf IS NULL OR char_length(cpf) = 11),
    CONSTRAINT chk_deputado_cpf_digitos CHECK (cpf IS NULL OR cpf ~ '^[0-9]+$')
);

-- 1.2. Partido
CREATE TABLE partido (
    idPartido       INTEGER         NOT NULL,
    siglaPartido    VARCHAR(20)     NOT NULL,
    CONSTRAINT pk_partido PRIMARY KEY (idPartido)
);

-- 1.3. Fornecedor
CREATE TABLE fornecedor (
    cnpjCPF         VARCHAR(14),
    nomeFornecedor  VARCHAR(255)    NULL,
    CONSTRAINT pk_fornecedor PRIMARY KEY (cnpjCPF),
    CONSTRAINT chk_fornecedor_doc_length CHECK (char_length(cnpjCPF) IN (11, 14)),
    CONSTRAINT chk_fornecedor_doc_digitos CHECK (cnpjCPF ~ '^[0-9]+$')
);

-- 1.4. Orgao
CREATE TABLE orgao (
    idOrgao         INTEGER,
    sigla           VARCHAR(50)     NULL,
    nome            TEXT            NOT NULL,
    codTipoOrgao    INTEGER         NOT NULL,
    tipoOrgao       VARCHAR(100)    NOT NULL,
    CONSTRAINT pk_orgao PRIMARY KEY (idOrgao)
);

-- 1.5. Evento
CREATE TABLE evento (
    idEvento        INTEGER         NOT NULL,
    descricao       TEXT            NOT NULL,
    descricaoTipo   VARCHAR(100)    NOT NULL,
    situacao        VARCHAR(50)     NOT NULL,
    dataHoraInicio  TIMESTAMP       NOT NULL,
    dataHoraFim     TIMESTAMP       NULL,
    CONSTRAINT pk_evento PRIMARY KEY (idEvento),
    CONSTRAINT chk_evento_datas CHECK (dataHoraFim IS NULL OR dataHoraFim >= dataHoraInicio)
);

-- 1.6. Proposicao
CREATE TABLE proposicao (
    idProposicao        INTEGER         NOT NULL,
    siglaTipo           VARCHAR(20)     NOT NULL,
    numero              INTEGER         NOT NULL,
    ano                 INTEGER         NOT NULL,
    ementa              TEXT            NULL,
    dataApresentacao    TIMESTAMP       NOT NULL,
    idSituacao          INTEGER         NULL,
    descricaoSituacao   VARCHAR(255)    NULL,
    dataUltimoStatus    TIMESTAMP       NULL,
    CONSTRAINT pk_proposicao PRIMARY KEY (idProposicao)
);

-- 1.7. Teto_CEAP
CREATE TABLE teto_ceap (
    siglaUF         VARCHAR(2)      NOT NULL,
    vigenciaInicio  DATE            NOT NULL,
    valorMensal     NUMERIC(10, 2)  NOT NULL,
    origemValor     VARCHAR(100)    NOT NULL,
    CONSTRAINT pk_teto_ceap PRIMARY KEY (siglaUF, vigenciaInicio),
    CONSTRAINT chk_teto_uf_length CHECK (char_length(siglaUF) = 2),
    CONSTRAINT chk_teto_valor CHECK (valorMensal > 0)
);

-- 1.8. Periodo_Recesso
CREATE TABLE periodo_recesso (
    dataInicio      DATE            NOT NULL,
    dataFim         DATE            NOT NULL,
    ano             INTEGER         NOT NULL,
    CONSTRAINT pk_periodo_recesso PRIMARY KEY (dataInicio),
    CONSTRAINT chk_recesso_datas CHECK (dataFim >= dataInicio)
);

-- 2.1. Despesa
CREATE TABLE despesa (
    idDespesa       BIGINT GENERATED ALWAYS AS IDENTITY,
    idDocumento     BIGINT          NULL,
    numeroDocumento VARCHAR(100)    NULL,
    tipoDocumento   VARCHAR(20)     NULL,
    dataEmissao     TIMESTAMP       NULL,
    mes             INTEGER         NOT NULL,
    ano             INTEGER         NOT NULL,
    numeroSubCota   INTEGER         NOT NULL,
    descricao       VARCHAR(255)    NOT NULL,
    valorDocumento  NUMERIC(12, 2)  NOT NULL,
    valorGlosa      NUMERIC(12, 2)  NOT NULL DEFAULT 0.00,
    valorLiquido    NUMERIC(12, 2)  NOT NULL,
    parcela         INTEGER         NOT NULL DEFAULT 0,
    urlDocumento    TEXT            NULL,
    idDeputado      INTEGER         NULL,
    cnpjCPF         VARCHAR(14)     NULL,
    CONSTRAINT pk_despesa PRIMARY KEY (idDespesa),
    CONSTRAINT fk_despesa_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_despesa_fornecedor FOREIGN KEY (cnpjCPF)
        REFERENCES Fornecedor (cnpjCPF) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT chk_despesa_mes CHECK (mes BETWEEN 1 AND 12)
);

-- 3.1. Mandato
CREATE TABLE mandato (
    idDeputado      INTEGER         NOT NULL,
    dataInicio      TIMESTAMP       NOT NULL,
    dataFim         TIMESTAMP       NULL,
    siglaUF         VARCHAR(2)      NOT NULL,
    CONSTRAINT pk_mandato PRIMARY KEY (idDeputado, dataInicio),
    CONSTRAINT fk_mandato_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_mandato_uf_length CHECK (char_length(siglaUF) = 2),
    CONSTRAINT chk_mandato_datas CHECK (dataFim IS NULL OR dataFim >= dataInicio)
);


-- 3.2. Filiacao_Partidaria
CREATE TABLE filiacao_partidaria (
    idDeputado          INTEGER         NOT NULL,
    dataInicio          TIMESTAMP       NOT NULL,
    dataFim             TIMESTAMP       NULL,
    siglaPartidoEpoca   VARCHAR(20)     NOT NULL,
    idPartido           INTEGER         NOT NULL,
    CONSTRAINT pk_filiacao_partidaria PRIMARY KEY (idDeputado, dataInicio),
    CONSTRAINT fk_filiacao_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_filiacao_partido FOREIGN KEY (idPartido)
        REFERENCES Partido (idPartido) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_filiacao_datas CHECK (dataFim IS NULL OR dataFim > dataInicio)
);

-- 4.1. Presenca_Evento
CREATE TABLE presenca_evento (
    idEvento        INTEGER         NOT NULL,
    idDeputado      INTEGER         NOT NULL,
    CONSTRAINT pk_presenca_evento PRIMARY KEY (idEvento, idDeputado),
    CONSTRAINT fk_presenca_evento FOREIGN KEY (idEvento)
        REFERENCES Evento (idEvento) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_presenca_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.2. Membro_Orgao
CREATE TABLE membro_orgao (
    idOrgao         INTEGER         NOT NULL,
    idDeputado      INTEGER         NOT NULL,
    cargo           VARCHAR(100)    NOT NULL,
    dataInicio      DATE            NOT NULL,
    dataFim         DATE            NULL,
    CONSTRAINT pk_membro_orgao PRIMARY KEY (idOrgao, idDeputado, cargo, dataInicio),
    CONSTRAINT fk_membro_orgao FOREIGN KEY (idOrgao)
        REFERENCES Orgao (idOrgao) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_membro_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.3. Evento_Orgao
CREATE TABLE evento_orgao (
    idEvento        INTEGER         NOT NULL,
    idOrgao         INTEGER         NOT NULL,
    CONSTRAINT pk_evento_orgao PRIMARY KEY (idEvento, idOrgao),
    CONSTRAINT fk_evento_orgao_evento FOREIGN KEY (idEvento)
        REFERENCES Evento (idEvento) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_evento_orgao_orgao FOREIGN KEY (idOrgao)
        REFERENCES Orgao (idOrgao) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.4. Autoria
CREATE TABLE autoria (
    idProposicao    INTEGER         NOT NULL,
    ordemAssinatura INTEGER         NOT NULL,
    idDeputado      INTEGER         NOT NULL,
    proponente      BOOLEAN         NOT NULL DEFAULT FALSE,
    CONSTRAINT pk_autoria PRIMARY KEY (idProposicao, ordemAssinatura),
    CONSTRAINT fk_autoria_proposicao FOREIGN KEY (idProposicao)
        REFERENCES Proposicao (idProposicao) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_autoria_deputado FOREIGN KEY (idDeputado)
        REFERENCES Deputado (idDeputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_autoria_ordem CHECK (ordemAssinatura > 0)
);

