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
DROP TABLE IF EXISTS evento_orgao CASCADE;
DROP TABLE IF EXISTS membro_orgao CASCADE;
DROP TABLE IF EXISTS presenca_evento CASCADE;
DROP TABLE IF EXISTS filiacao_partidaria CASCADE;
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
    id_deputado     INTEGER         NOT NULL,
    nome            VARCHAR(150)    NOT NULL,
    nome_civil      VARCHAR(255)    NULL,
    cpf             VARCHAR(11)     NULL,
    CONSTRAINT pk_deputado PRIMARY KEY (id_deputado),
    CONSTRAINT unq_deputado_cpf UNIQUE (cpf),
    CONSTRAINT chk_deputado_cpf_length CHECK (cpf IS NULL OR char_length(cpf) = 11),
    CONSTRAINT chk_deputado_cpf_digitos CHECK (cpf IS NULL OR cpf ~ '^[0-9]+$')
);

-- 1.2. Partido
CREATE TABLE partido (
    id_partido      INTEGER         NOT NULL,
    sigla_partido   VARCHAR(20)     NOT NULL,
    CONSTRAINT pk_partido PRIMARY KEY (id_partido)
);

-- 1.3. Fornecedor
CREATE TABLE fornecedor (
    cnpj_cpf        VARCHAR(14),
    nome_fornecedor VARCHAR(255)    NULL,
    CONSTRAINT pk_fornecedor PRIMARY KEY (cnpj_cpf),
    CONSTRAINT chk_fornecedor_doc_length CHECK (char_length(cnpj_cpf) IN (11, 14)),
    CONSTRAINT chk_fornecedor_doc_digitos CHECK (cnpj_cpf ~ '^[0-9]+$')
);

-- 1.4. Orgao
CREATE TABLE orgao (
    id_orgao        INTEGER,
    sigla           VARCHAR(50)     NULL,
    nome            TEXT            NOT NULL,
    cod_tipo_orgao  INTEGER         NOT NULL,
    tipo_orgao      VARCHAR(100)    NOT NULL,
    CONSTRAINT pk_orgao PRIMARY KEY (id_orgao)
);

-- 1.5. Evento
CREATE TABLE evento (
    id_evento        INTEGER         NOT NULL,
    descricao        TEXT            NOT NULL,
    descricao_tipo   VARCHAR(100)    NOT NULL,
    situacao         VARCHAR(50)     NOT NULL,
    data_hora_inicio TIMESTAMP       NOT NULL,
    data_hora_fim    TIMESTAMP       NULL,
    CONSTRAINT pk_evento PRIMARY KEY (id_evento),
    CONSTRAINT chk_evento_datas CHECK (data_hora_fim IS NULL OR data_hora_fim >= data_hora_inicio)
);

-- 1.6. Proposicao
CREATE TABLE proposicao (
    id_proposicao      INTEGER         NOT NULL,
    sigla_tipo         VARCHAR(20)     NOT NULL,
    numero             INTEGER         NOT NULL,
    ano                INTEGER         NOT NULL,
    ementa             TEXT            NULL,
    data_apresentacao  TIMESTAMP       NOT NULL,
    id_situacao        INTEGER         NULL,
    descricao_situacao VARCHAR(255)    NULL,
    data_ultimo_status TIMESTAMP       NULL,
    CONSTRAINT pk_proposicao PRIMARY KEY (id_proposicao)
);

-- 1.7. Teto_CEAP
CREATE TABLE teto_ceap (
    sigla_uf        VARCHAR(2)      NOT NULL,
    vigencia_inicio DATE            NOT NULL,
    valor_mensal    NUMERIC(10, 2)  NOT NULL,
    origem_valor    VARCHAR(100)    NOT NULL,
    CONSTRAINT pk_teto_ceap PRIMARY KEY (sigla_uf, vigencia_inicio),
    CONSTRAINT chk_teto_uf_length CHECK (char_length(sigla_uf) = 2),
    CONSTRAINT chk_teto_valor CHECK (valor_mensal > 0)
);

-- 1.8. Periodo_Recesso
CREATE TABLE periodo_recesso (
    data_inicio     DATE            NOT NULL,
    data_fim        DATE            NOT NULL,
    ano             INTEGER         NOT NULL,
    CONSTRAINT pk_periodo_recesso PRIMARY KEY (data_inicio),
    CONSTRAINT chk_recesso_datas CHECK (data_fim >= data_inicio)
);

-- 2.1. Despesa
CREATE TABLE despesa (
    id_despesa       BIGINT GENERATED ALWAYS AS IDENTITY,
    id_documento     BIGINT          NULL,
    numero_documento VARCHAR(100)    NULL,
    tipo_documento   VARCHAR(20)     NULL,
    data_emissao     TIMESTAMP       NULL,
    mes              INTEGER         NOT NULL,
    ano              INTEGER         NOT NULL,
    numero_sub_cota  INTEGER         NOT NULL,
    descricao        VARCHAR(255)    NOT NULL,
    valor_documento  NUMERIC(12, 2)  NOT NULL,
    valor_glosa      NUMERIC(12, 2)  NOT NULL DEFAULT 0.00,
    valor_liquido    NUMERIC(12, 2)  NOT NULL,
    parcela          INTEGER         NOT NULL DEFAULT 0,
    url_documento    TEXT            NULL,
    id_deputado      INTEGER         NULL,
    cnpj_cpf         VARCHAR(14)     NULL,
    CONSTRAINT pk_despesa PRIMARY KEY (id_despesa),
    CONSTRAINT fk_despesa_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_despesa_fornecedor FOREIGN KEY (cnpj_cpf)
        REFERENCES fornecedor (cnpj_cpf) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT chk_despesa_mes CHECK (mes BETWEEN 1 AND 12)
);

-- 3.1. Mandato
CREATE TABLE mandato (
    id_deputado     INTEGER         NOT NULL,
    data_inicio     TIMESTAMP       NOT NULL,
    data_fim        TIMESTAMP       NULL,
    sigla_uf        VARCHAR(2)      NOT NULL,
    CONSTRAINT pk_mandato PRIMARY KEY (id_deputado, data_inicio),
    CONSTRAINT fk_mandato_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_mandato_uf_length CHECK (char_length(sigla_uf) = 2),
    CONSTRAINT chk_mandato_datas CHECK (data_fim IS NULL OR data_fim >= data_inicio)
);

-- 3.2. Filiacao_Partidaria
CREATE TABLE filiacao_partidaria (
    id_deputado         INTEGER         NOT NULL,
    data_inicio         TIMESTAMP       NOT NULL,
    data_fim            TIMESTAMP       NULL,
    sigla_partido_epoca VARCHAR(20)     NOT NULL,
    id_partido          INTEGER         NOT NULL,
    CONSTRAINT pk_filiacao_partidaria PRIMARY KEY (id_deputado, data_inicio),
    CONSTRAINT fk_filiacao_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_filiacao_partido FOREIGN KEY (id_partido)
        REFERENCES partido (id_partido) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_filiacao_datas CHECK (data_fim IS NULL OR data_fim > data_inicio)
);

-- 4.1. Presenca_Evento
CREATE TABLE presenca_evento (
    id_evento       INTEGER         NOT NULL,
    id_deputado     INTEGER         NOT NULL,
    CONSTRAINT pk_presenca_evento PRIMARY KEY (id_evento, id_deputado),
    CONSTRAINT fk_presenca_evento FOREIGN KEY (id_evento)
        REFERENCES evento (id_evento) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_presenca_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.2. Membro_Orgao
CREATE TABLE membro_orgao (
    id_orgao        INTEGER         NOT NULL,
    id_deputado     INTEGER         NOT NULL,
    cargo           VARCHAR(100)    NOT NULL,
    data_inicio     DATE            NOT NULL,
    data_fim        DATE            NULL,
    CONSTRAINT pk_membro_orgao PRIMARY KEY (id_orgao, id_deputado, cargo, data_inicio),
    CONSTRAINT fk_membro_orgao FOREIGN KEY (id_orgao)
        REFERENCES orgao (id_orgao) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_membro_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.3. Evento_Orgao
CREATE TABLE evento_orgao (
    id_evento       INTEGER         NOT NULL,
    id_orgao        INTEGER         NOT NULL,
    CONSTRAINT pk_evento_orgao PRIMARY KEY (id_evento, id_orgao),
    CONSTRAINT fk_evento_orgao_evento FOREIGN KEY (id_evento)
        REFERENCES evento (id_evento) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_evento_orgao_orgao FOREIGN KEY (id_orgao)
        REFERENCES orgao (id_orgao) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4.4. Autoria
CREATE TABLE autoria (
    id_proposicao    INTEGER         NOT NULL,
    ordem_assinatura INTEGER         NOT NULL,
    id_deputado      INTEGER         NOT NULL,
    proponente       BOOLEAN         NOT NULL DEFAULT FALSE,
    CONSTRAINT pk_autoria PRIMARY KEY (id_proposicao, ordem_assinatura),
    CONSTRAINT fk_autoria_proposicao FOREIGN KEY (id_proposicao)
        REFERENCES proposicao (id_proposicao) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_autoria_deputado FOREIGN KEY (id_deputado)
        REFERENCES deputado (id_deputado) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_autoria_ordem CHECK (ordem_assinatura > 0)
);
