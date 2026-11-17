# Resumo da Fase 01 da 2VA

Projeto de FBD (UAST/UFRPE) sobre os dados abertos da Câmara dos Deputados de 2023 a 2026. Nosso subtema é a **Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados**.

Juntamos aqui tudo o que foi pedido nesta fase, dividido nas seções do enunciado:

1. [Alterações no DER](#1-alterações-no-der)
2. [Projeto lógico](#2-projeto-lógico): modelo relacional, dicionário de dados e grau de normalização
3. [Scripts SQL de criação das tabelas](#3-scripts-sql-de-criação-das-tabelas)
4. [Dump do banco](#4-dump-do-banco)

Se quiser ver alguma parte com mais detalhe, os arquivos completos estão nesta mesma pasta: [`DER.png`](DER.png), [`modelo relacional.png`](modelo%20relacional.png), [`dicionario.md`](dicionario.md), [`Grau de normalizacao das tabelas.md`](Grau%20de%20normalizacao%20das%20tabelas.md), [`esquema_relacional.sql`](esquema_relacional.sql) e [`popular_banco.py`](popular_banco.py).

---

## 1. Alterações no DER

O DER novo é o [`DER.png`](DER.png) desta pasta (o editável é o [`DER.drawio`](DER.drawio)). Comparando com o da 1VA ([`docs/1va/phase02/DER.png`](../../1va/phase02/DER.png)), mudamos o seguinte:

- **Evento agora é identificado por `idEvento`.** Antes estava `idOrgao`, o que não fazia sentido, já que um órgão promove vários eventos.
- **Fornecedor passou a ter participação total em Recebe, (1,N).** Fornecedor só entra no banco se recebeu alguma despesa.
- **As cardinalidades de Despesa em Recebe e Realiza, e de Deputado em Realiza, foram revistas** e aparecem como (1,N) no diagrama.
- **Os atributos de Partido** agora são ligados por linhas simples, como os das outras entidades. Antes estavam com setas.
- **Tiramos a nota lateral** que falava das ligações feitas por consulta. Elas estão explicadas no dicionário.

Quando carregamos os dados, conferimos as cardinalidades de Despesa, e o banco segue as do dicionário:

- **Deputado — Despesa: (0,N) e (0,1).** Só 646 dos 7.889 deputados têm despesa, e 7.843 despesas (de lideranças e de legislaturas anteriores) não têm deputado.
- **Fornecedor — Despesa: (1,N) e (0,1).** Todo fornecedor tem despesa, mas 153.460 despesas vêm sem CPF/CNPJ de fornecedor.

---

## 2. Projeto lógico

### 2.1. Modelo relacional

![Modelo relacional](modelo%20relacional.png)

O mesmo modelo em texto. A chave primária está entre `[ ]`, e a seta `→` indica para qual tabela a chave estrangeira aponta.

```text
deputado            ([idDeputado], nome, nomeCivil, cpf)
partido             ([idPartido], siglaPartido)
fornecedor          ([cnpjCPF], nomeFornecedor)
orgao               ([idOrgao], sigla, nome, codTipoOrgao, tipoOrgao)
evento              ([idEvento], descricao, descricaoTipo, situacao, dataHoraInicio, dataHoraFim)
proposicao          ([idProposicao], siglaTipo, numero, ano, ementa, dataApresentacao,
                     idSituacao, descricaoSituacao, dataUltimoStatus)
teto_ceap           ([siglaUF, vigenciaInicio], valorMensal, origemValor)
periodo_recesso     ([dataInicio], dataFim, ano)
despesa             ([idDespesa], idDocumento, numeroDocumento, tipoDocumento, dataEmissao, mes, ano,
                     numeroSubCota, descricao, valorDocumento, valorGlosa, valorLiquido, parcela,
                     urlDocumento, idDeputado → deputado, cnpjCPF → fornecedor)
mandato             ([idDeputado → deputado, dataInicio], dataFim, siglaUF)
filiacao_partidaria ([idDeputado → deputado, dataInicio], dataFim, siglaPartidoEpoca, idPartido → partido)
presenca_evento     ([idEvento → evento, idDeputado → deputado])
membro_orgao        ([idOrgao → orgao, idDeputado → deputado, cargo, dataInicio], dataFim)
evento_orgao        ([idEvento → evento, idOrgao → orgao])
autoria             ([idProposicao → proposicao, ordemAssinatura], idDeputado → deputado, proponente)
```

São 15 tabelas:

- **9 entidades comuns:** deputado, partido, fornecedor, órgão, evento, proposição, teto da cota, recesso e despesa.
- **2 entidades fracas:** mandato e filiação partidária, que dependem do deputado.
- **4 tabelas de ligação:** presença em evento, membro de órgão, evento-órgão e autoria.

Despesa não tem chave estrangeira para mandato, filiação, teto e recesso. Fazemos essas ligações nas consultas, cruzando data e UF.

### 2.2. Dicionário de dados

Esta é uma versão enxuta. A completa, com relacionamentos, atributos derivados e as restrições uma a uma, está no [`dicionario.md`](dicionario.md).

**deputado**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idDeputado` | `INTEGER` | Código do deputado (chave primária) |
| `nome` | `VARCHAR(150)` | Nome parlamentar |
| `nomeCivil` | `VARCHAR(255)` | Nome civil; pode ficar vazio |
| `cpf` | `VARCHAR(11)` | CPF, sem repetição. É por ele que ligamos as despesas ao deputado; pode ficar vazio |

**partido**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idPartido` | `INTEGER` | Código do partido (chave primária) |
| `siglaPartido` | `VARCHAR(20)` | Sigla atual |

**fornecedor**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `cnpjCPF` | `VARCHAR(14)` | CPF ou CNPJ só com números (chave primária) |
| `nomeFornecedor` | `VARCHAR(255)` | Nome ou razão social |

**orgao**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idOrgao` | `INTEGER` | Código do órgão (chave primária) |
| `sigla` | `VARCHAR(50)` | Sigla, como `PLEN`; pode ficar vazia |
| `nome` | `TEXT` | Nome do órgão |
| `codTipoOrgao` | `INTEGER` | Código do tipo de órgão |
| `tipoOrgao` | `VARCHAR(100)` | Nome do tipo de órgão |

**evento**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idEvento` | `INTEGER` | Código do evento (chave primária) |
| `descricao` | `TEXT` | Assunto do evento |
| `descricaoTipo` | `VARCHAR(100)` | Tipo, como sessão deliberativa ou reunião |
| `situacao` | `VARCHAR(50)` | Se foi encerrado, cancelado etc. |
| `dataHoraInicio` | `TIMESTAMP` | Quando começou |
| `dataHoraFim` | `TIMESTAMP` | Quando terminou; pode ficar vazio |

**proposicao**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idProposicao` | `INTEGER` | Código da proposição (chave primária) |
| `siglaTipo` | `VARCHAR(20)` | Tipo, como `PL` para projeto de lei |
| `numero` | `INTEGER` | Número |
| `ano` | `INTEGER` | Ano |
| `ementa` | `TEXT` | Resumo do conteúdo; pode ficar vazio |
| `dataApresentacao` | `TIMESTAMP` | Quando foi apresentada |
| `idSituacao` | `INTEGER` | Código da situação atual (`1140` quer dizer que virou lei); pode ficar vazio |
| `descricaoSituacao` | `VARCHAR(255)` | Descrição da situação; pode ficar vazia |
| `dataUltimoStatus` | `TIMESTAMP` | Data da última mudança de situação |

**teto_ceap**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `siglaUF` | `VARCHAR(2)` | UF (chave primária, junto com a vigência) |
| `vigenciaInicio` | `DATE` | A partir de quando o valor vale |
| `valorMensal` | `NUMERIC(10,2)` | Teto mensal da cota em reais, sempre maior que zero |
| `origemValor` | `VARCHAR(100)` | Se o valor é oficial ou foi calculado por nós |

**periodo_recesso**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `dataInicio` | `DATE` | Primeiro dia do recesso (chave primária) |
| `dataFim` | `DATE` | Último dia do recesso |
| `ano` | `INTEGER` | Ano de referência |

**despesa**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idDespesa` | `BIGINT` | Número gerado pelo banco (chave primária). Criamos porque `idDocumento` tem vazios e repetições |
| `idDocumento` | `BIGINT` | Código do documento na Câmara |
| `numeroDocumento` | `VARCHAR(100)` | Número da nota ou do recibo |
| `tipoDocumento` | `VARCHAR(20)` | Tipo de comprovante |
| `dataEmissao` | `TIMESTAMP` | Quando a nota foi emitida; pode ficar vazia |
| `mes` | `INTEGER` | Mês em que a despesa conta, de 1 a 12 |
| `ano` | `INTEGER` | Ano em que a despesa conta |
| `numeroSubCota` | `INTEGER` | Código da categoria do gasto |
| `descricao` | `VARCHAR(255)` | Nome da categoria, como passagens ou combustível |
| `valorDocumento` | `NUMERIC(12,2)` | Valor da nota |
| `valorGlosa` | `NUMERIC(12,2)` | Valor glosado, zero se não houver |
| `valorLiquido` | `NUMERIC(12,2)` | Valor que conta de fato. Fica negativo quando é devolução ou estorno |
| `parcela` | `INTEGER` | Número da parcela, zero se não houver |
| `urlDocumento` | `TEXT` | Link para o comprovante |
| `idDeputado` | `INTEGER` | Quem gastou (chave estrangeira para deputado); pode ficar vazio |
| `cnpjCPF` | `VARCHAR(14)` | Quem recebeu (chave estrangeira para fornecedor); pode ficar vazio |

**mandato**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idDeputado` | `INTEGER` | De quem é o mandato (chave primária e estrangeira) |
| `dataInicio` | `TIMESTAMP` | Quando começou (chave primária) |
| `dataFim` | `TIMESTAMP` | Quando terminou; vazio se ainda está em exercício |
| `siglaUF` | `VARCHAR(2)` | UF pela qual foi eleito, usada para achar o teto da cota |

**filiacao_partidaria**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idDeputado` | `INTEGER` | Deputado (chave primária e estrangeira) |
| `dataInicio` | `TIMESTAMP` | Quando entrou no partido (chave primária) |
| `dataFim` | `TIMESTAMP` | Quando saiu; vazio se é a filiação atual |
| `siglaPartidoEpoca` | `VARCHAR(20)` | Sigla que o partido tinha na época |
| `idPartido` | `INTEGER` | Partido (chave estrangeira) |

**presenca_evento**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idEvento` | `INTEGER` | Evento (chave primária e estrangeira) |
| `idDeputado` | `INTEGER` | Deputado que esteve presente (chave primária e estrangeira) |

**membro_orgao**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idOrgao` | `INTEGER` | Órgão (chave primária e estrangeira) |
| `idDeputado` | `INTEGER` | Deputado (chave primária e estrangeira) |
| `cargo` | `VARCHAR(100)` | Titular, suplente, presidente etc. (chave primária) |
| `dataInicio` | `DATE` | Quando entrou (chave primária) |
| `dataFim` | `DATE` | Quando saiu; pode ficar vazio |

**evento_orgao**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idEvento` | `INTEGER` | Evento (chave primária e estrangeira) |
| `idOrgao` | `INTEGER` | Órgão que fez o evento (chave primária e estrangeira) |

**autoria**

| Coluna | Tipo | O que guarda |
| --- | --- | --- |
| `idProposicao` | `INTEGER` | Proposição (chave primária e estrangeira) |
| `ordemAssinatura` | `INTEGER` | Ordem em que o deputado assinou (chave primária) |
| `idDeputado` | `INTEGER` | Deputado autor (chave estrangeira) |
| `proponente` | `BOOLEAN` | Se ele é o proponente |

### 2.3. Grau de normalização

A análise completa está no [`Grau de normalizacao das tabelas.md`](Grau%20de%20normalizacao%20das%20tabelas.md). Em resumo:

- **As 15 tabelas estão na 1FN e na 2FN.** Todos os campos guardam um valor só, toda tabela tem chave primária, e nas chaves compostas nenhum campo depende de só um pedaço da chave.
- **12 tabelas chegam à 3FN.**
- **Três ficam na 2FN**, porque têm um campo que depende de outro campo que não é chave:
  - em `orgao`, `codTipoOrgao → tipoOrgao`;
  - em `proposicao`, `idSituacao → descricaoSituacao`;
  - em `despesa`, `numeroSubCota → descricao`.

Para levar essas três à 3FN, bastaria separar os tipos de órgão, as situações e as categorias de gasto em tabelas próprias. Decidimos deixar como está, porque esses campos já vêm prontos da Câmara e só aparecem nas consultas.

---

## 3. Scripts SQL de criação das tabelas

É o mesmo conteúdo do [`esquema_relacional.sql`](esquema_relacional.sql), em PostgreSQL:

```sql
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
```

---

## 4. Dump do banco

O dump é o arquivo **`dump_camara.sql`**, nesta mesma pasta: [`docs/2va/phase01/dump_camara.sql`](dump_camara.sql).

Ele traz as 15 tabelas já populadas, com chaves, restrições e índices. Foi gerado com `pg_dump` no PostgreSQL 17. Tem uns 235 MB, então fica no Git LFS, como os JSON da pasta `data/`.

Quantas linhas há em cada tabela:

| Tabela | Linhas | Tabela | Linhas |
| --- | ---: | --- | ---: |
| `deputado` | 7.889 | `periodo_recesso` | 9 |
| `partido` | 56 | `mandato` | 966 |
| `fornecedor` | 45.226 | `filiacao_partidaria` | 857 |
| `despesa` | 775.769 | `presenca_evento` | 354.200 |
| `proposicao` | 275.905 | `membro_orgao` | 13.235 |
| `orgao` | 3.875 | `evento_orgao` | 10.528 |
| `evento` | 10.466 | `autoria` | 426.673 |
| `teto_ceap` | 54 | | |

Para restaurar, rode na raiz do repositório:

```bash
createdb -U postgres camara
psql -U postgres -d camara -f docs/2va/phase01/dump_camara.sql
```

Também dá para montar o banco do zero a partir dos JSON, em PostgreSQL ou SQLite, com o [`popular_banco.py`](popular_banco.py). O passo a passo está na seção "Como popular o banco" do [README](../../../README.md).
