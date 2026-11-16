"""Cria e popula o banco do projeto a partir dos JSONs de data/raw e data/complementar.

Uso (a partir da raiz do repositório):
    python docs/2va/phase01/popular_banco.py              # SQLite em docs/2va/phase01/camara.db
    python docs/2va/phase01/popular_banco.py --postgres   # PostgreSQL

SQLite é o padrão e só usa a biblioteca padrão do Python. No PostgreSQL, a
conexão usa as variáveis padrão (PGHOST, PGPORT, PGUSER, PGPASSWORD); sem elas,
vale localhost:5432, usuário postgres. O banco se chama camara (ou o valor de
PGDATABASE) e é criado se ainda não existir. Precisa do psycopg2
(pip install psycopg2-binary).

A carga tem duas etapas:
1. Apoio: cada arquivo JSON é copiado, sem tratamento, para uma tabela stg_*
   (todas as colunas como texto), com o nome do arquivo e a linha de origem.
2. Final: as tabelas são criadas pelo DDL de esquema_relacional.sql (nesta pasta)
   e preenchidas com INSERT ... SELECT a partir das tabelas de apoio, aplicando
   as regras de limpeza descritas em cada consulta.

O SQL está no dialeto do PostgreSQL, o mesmo do esquema. Para o SQLite, o script
traduz o que muda (conversões de tipo, CHECKs com expressão regular, IDENTITY).

Se a carga falhar no meio, o banco fica como estava: no PostgreSQL tudo roda numa
transação só; no SQLite a carga é feita num arquivo novo, que só substitui o
camara.db no fim. As tabelas de apoio ficam no banco para conferência.
"""

import io
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[2]
DADOS = RAIZ / "data"
ESQUEMA = PASTA / "esquema_relacional.sql"
ARQUIVO_SQLITE = PASTA / "camara.db"
NOME_BANCO = os.environ.get("PGDATABASE", "camara")


def importar_psycopg2():
    try:
        import psycopg2
    except ImportError:
        sys.exit("Falta o psycopg2. Instale com: pip install psycopg2-binary")
    return psycopg2


def conectar_postgres(banco=NOME_BANCO):
    """Conexão com o PostgreSQL; host, porta, usuário e senha vêm das variáveis PG*."""
    psycopg2 = importar_psycopg2()
    padrao = {"host": "localhost", "user": "postgres"}
    parametros = {k: v for k, v in padrao.items() if f"PG{k.upper()}" not in os.environ}
    return psycopg2.connect(dbname=banco, connect_timeout=5, **parametros)


# ---------------------------------------------------------------------------
# Etapa 1: tabelas de apoio
# ---------------------------------------------------------------------------

# tabela de apoio -> (arquivos em data/, campos copiados; "a.b" lê um campo aninhado)
FONTES = {
    "stg_deputado": (
        "raw/Deputados/deputados.json",
        ["uri", "nome", "nomeCivil"],
    ),
    "stg_deputado_detalhe": (
        "complementar/Deputados/deputadosDetalhes.json",
        ["id", "cpf"],
    ),
    "stg_historico": (
        "complementar/Deputados/deputadosHistorico.json",
        ["idDeputado", "idLegislatura", "dataHora", "descricaoStatus", "situacao",
         "siglaPartido", "uriPartido", "siglaUf"],
    ),
    "stg_despesa": (
        "raw/Despesas/*/Ano-*.json",
        ["nomeParlamentar", "cpf", "fornecedor", "cnpjCPF", "idDocumento", "numero",
         "tipoDocumento", "dataEmissao", "mes", "ano", "numeroSubCota", "descricao",
         "valorDocumento", "valorGlosa", "valorLiquido", "parcela", "urlDocumento"],
    ),
    "stg_proposicao": (
        "raw/Proposicoes/proposicoes-*.json",
        ["id", "siglaTipo", "numero", "ano", "ementa", "dataApresentacao",
         "ultimoStatus.idSituacao", "ultimoStatus.descricaoSituacao", "ultimoStatus.data"],
    ),
    "stg_autoria": (
        "raw/Proposicoes/proposicoesAutores-*.json",
        ["idProposicao", "uriAutor", "codTipoAutor", "tipoAutor", "ordemAssinatura",
         "proponente"],
    ),
    "stg_orgao": (
        "raw/Orgaos/orgaos.json",
        ["uri", "sigla", "nome", "codTipoOrgao", "tipoOrgao"],
    ),
    "stg_membro_orgao": (
        "raw/Orgaos/orgaosDeputados-L57.json",
        ["uriOrgao", "uriDeputado", "cargo", "dataInicio", "dataFim"],
    ),
    "stg_evento": (
        "raw/Eventos/eventos-*.json",
        ["id", "descricao", "descricaoTipo", "situacao", "dataHoraInicio", "dataHoraFim"],
    ),
    "stg_evento_orgao": (
        "complementar/Eventos/eventosOrgaos-*.json",
        ["idEvento", "idOrgao"],
    ),
    "stg_presenca": (
        "complementar/Eventos/eventosPresencaDeputados-*.json",
        ["idEvento", "idDeputado"],
    ),
    "stg_teto": (
        "complementar/Referencia/tetoCEAP.json",
        ["siglaUF", "vigenciaInicio", "valorMensal", "origemValor"],
    ),
    "stg_recesso": (
        "complementar/Referencia/periodosRecesso.json",
        ["ano", "dataInicio", "dataFim"],
    ),
}

# Funções usadas pela carga e pela conferência (no SQLite, as equivalentes em Python abaixo).
FUNCOES = r"""
CREATE OR REPLACE FUNCTION so_digitos(texto TEXT) RETURNS TEXT
LANGUAGE sql IMMUTABLE AS $$
    SELECT NULLIF(regexp_replace(texto, '\D', '', 'g'), '')
$$;

CREATE OR REPLACE FUNCTION id_da_uri(uri TEXT) RETURNS INTEGER
LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN final ~ '^[0-9]+$' THEN final::INTEGER END
    FROM (SELECT regexp_replace(rtrim(uri, '/'), '^.*/', '') AS final) u
$$;
"""


def so_digitos(texto):
    return None if texto is None else re.sub(r"\D", "", texto) or None


def id_da_uri(uri):
    if uri is None:
        return None
    final = uri.rstrip("/").rsplit("/", 1)[-1]
    return int(final) if re.fullmatch("[0-9]+", final) else None


def ler_dados(caminho):
    with open(caminho, "rb") as f:
        inicio = f.read(40)
    if inicio.startswith(b"version https://git-lfs"):
        sys.exit(f"{caminho} veio só como ponteiro do Git LFS, sem os dados. "
                 "Instale o Git LFS (git lfs install) e baixe os arquivos com 'git lfs pull'.")
    with open(caminho, encoding="utf-8") as f:
        # Números decimais ficam como o texto original, sem passar por float.
        return json.load(f, parse_float=str)["dados"]


def campo(registro, caminho):
    for parte in caminho.split("."):
        registro = registro.get(parte) if isinstance(registro, dict) else None
    return registro


def texto(valor):
    if valor is None:
        return None
    if isinstance(valor, bool):
        return "true" if valor else "false"
    return str(valor)


def carregar_apoio(banco):
    for tabela, (padrao, campos) in FONTES.items():
        colunas = [c.replace(".", "_") for c in campos]
        banco.executar(f"DROP TABLE IF EXISTS {tabela}")
        banco.executar(f"CREATE TABLE {tabela} (arquivo TEXT, linha INTEGER, "
                       + ", ".join(f"{c} TEXT" for c in colunas) + ")")
        arquivos = sorted(DADOS.glob(padrao))
        if not arquivos:
            sys.exit(f"Nenhum arquivo encontrado para {padrao} em {DADOS}.")
        total = 0
        for arquivo in arquivos:
            registros = ler_dados(arquivo)
            banco.copiar(tabela, ["arquivo", "linha", *colunas],
                         ([arquivo.name, linha, *(texto(campo(r, c)) for c in campos)]
                          for linha, r in enumerate(registros, start=1)))
            total += len(registros)
        print(f"  {tabela:<22} {formatar(total):>9} linhas de {len(arquivos)} arquivo(s)")


# ---------------------------------------------------------------------------
# Etapa 2: tabelas finais
# ---------------------------------------------------------------------------

# Índices para as consultas de análise; não fazem parte do modelo.
INDICES = """
CREATE INDEX ix_despesa_deputado    ON Despesa (idDeputado);
CREATE INDEX ix_despesa_fornecedor  ON Despesa (cnpjCPF);
CREATE INDEX ix_despesa_emissao     ON Despesa (dataEmissao);
CREATE INDEX ix_presenca_deputado   ON Presenca_Evento (idDeputado);
CREATE INDEX ix_membro_deputado     ON Membro_Orgao (idDeputado);
CREATE INDEX ix_evento_orgao_orgao  ON Evento_Orgao (idOrgao);
CREATE INDEX ix_autoria_deputado    ON Autoria (idDeputado);
"""

# Ordem de execução: tabelas referenciadas antes das que as referenciam.
CARGA = [
    ("Deputado", """
        -- id vem do final da URI; CPF vem do complemento (só os 647 da 57ª legislatura).
        INSERT INTO Deputado (idDeputado, nome, nomeCivil, cpf)
        SELECT id_da_uri(d.uri), NULLIF(d.nome, ''), NULLIF(d.nomeCivil, ''), so_digitos(dd.cpf)
        FROM stg_deputado d
        LEFT JOIN stg_deputado_detalhe dd ON dd.id::INTEGER = id_da_uri(d.uri)
    """),
    ("Partido", """
        -- Partidos do histórico, com a sigla do registro mais recente de cada um.
        INSERT INTO Partido (idPartido, siglaPartido)
        SELECT idPartido, siglaPartido
        FROM (
            SELECT id_da_uri(uriPartido) AS idPartido, siglaPartido,
                   ROW_NUMBER() OVER (PARTITION BY id_da_uri(uriPartido)
                                      ORDER BY dataHora::TIMESTAMP DESC) AS n
            FROM stg_historico
            WHERE NULLIF(uriPartido, '') IS NOT NULL
        ) p
        WHERE n = 1
    """),
    ("Fornecedor", """
        -- Documento só com dígitos (11 = CPF, 14 = CNPJ); o nome é o mais frequente nas despesas.
        INSERT INTO Fornecedor (cnpjCPF, nomeFornecedor)
        SELECT doc, nome
        FROM (
            SELECT doc, nome,
                   ROW_NUMBER() OVER (PARTITION BY doc
                                      ORDER BY qtd DESC, nome IS NULL, nome COLLATE "C") AS n
            FROM (
                SELECT so_digitos(cnpjCPF) AS doc, NULLIF(TRIM(fornecedor), '') AS nome, COUNT(*) AS qtd
                FROM stg_despesa
                GROUP BY 1, 2
            ) contagem
            WHERE length(doc) IN (11, 14)
        ) f
        WHERE n = 1
    """),
    ("Despesa", """
        -- idDespesa é gerado pelo banco, na ordem de arquivo e linha.
        -- Deputado pelo CPF e fornecedor pelo documento; sem correspondência, a FK fica nula.
        -- Glosa vazia (2.852, quase todas complementação de auxílio-moradia) vira 0, o padrão do esquema.
        INSERT INTO Despesa (idDocumento, numeroDocumento, tipoDocumento, dataEmissao, mes, ano,
                             numeroSubCota, descricao, valorDocumento, valorGlosa, valorLiquido,
                             parcela, urlDocumento, idDeputado, cnpjCPF)
        SELECT NULLIF(s.idDocumento, '0')::BIGINT, NULLIF(s.numero, ''), NULLIF(s.tipoDocumento, ''),
               NULLIF(s.dataEmissao, '')::TIMESTAMP, s.mes::INTEGER, s.ano::INTEGER,
               s.numeroSubCota::INTEGER, NULLIF(s.descricao, ''),
               NULLIF(s.valorDocumento, '')::NUMERIC, COALESCE(NULLIF(s.valorGlosa, '')::NUMERIC, 0),
               s.valorLiquido::NUMERIC, s.parcela::INTEGER, NULLIF(s.urlDocumento, ''),
               d.idDeputado, f.cnpjCPF
        FROM stg_despesa s
        LEFT JOIN Deputado d ON d.cpf = so_digitos(s.cpf)
        LEFT JOIN Fornecedor f ON f.cnpjCPF = so_digitos(s.cnpjCPF)
        ORDER BY s.arquivo COLLATE "C", s.linha
    """),
    ("Proposicao", """
        -- Se a mesma proposição vier em mais de um arquivo, fica o status mais recente.
        INSERT INTO Proposicao (idProposicao, siglaTipo, numero, ano, ementa, dataApresentacao,
                                idSituacao, descricaoSituacao, dataUltimoStatus)
        SELECT id, siglaTipo, numero, ano, ementa, dataApresentacao, idSituacao, descricaoSituacao, dataStatus
        FROM (
            SELECT id::INTEGER AS id, NULLIF(siglaTipo, '') AS siglaTipo, numero::INTEGER AS numero,
                   ano::INTEGER AS ano, NULLIF(ementa, '') AS ementa,
                   NULLIF(dataApresentacao, '')::TIMESTAMP AS dataApresentacao,
                   NULLIF(ultimoStatus_idSituacao, '')::INTEGER AS idSituacao,
                   NULLIF(ultimoStatus_descricaoSituacao, '') AS descricaoSituacao,
                   NULLIF(ultimoStatus_data, '')::TIMESTAMP AS dataStatus,
                   ROW_NUMBER() OVER (PARTITION BY id::INTEGER
                                      ORDER BY NULLIF(ultimoStatus_data, '')::TIMESTAMP DESC NULLS LAST) AS n
            FROM stg_proposicao
        ) p
        WHERE n = 1
    """),
    ("Orgao", """
        INSERT INTO Orgao (idOrgao, sigla, nome, codTipoOrgao, tipoOrgao)
        SELECT id_da_uri(uri), NULLIF(sigla, ''), NULLIF(nome, ''), codTipoOrgao::INTEGER,
               NULLIF(tipoOrgao, '')
        FROM stg_orgao
    """),
    ("Evento", """
        INSERT INTO Evento (idEvento, descricao, descricaoTipo, situacao, dataHoraInicio, dataHoraFim)
        SELECT id::INTEGER, NULLIF(descricao, ''), NULLIF(descricaoTipo, ''), NULLIF(situacao, ''),
               NULLIF(dataHoraInicio, '')::TIMESTAMP, NULLIF(dataHoraFim, '')::TIMESTAMP
        FROM stg_evento
    """),
    ("Teto_CEAP", """
        INSERT INTO Teto_CEAP (siglaUF, vigenciaInicio, valorMensal, origemValor)
        SELECT siglaUF, vigenciaInicio::DATE, valorMensal::NUMERIC, NULLIF(origemValor, '')
        FROM stg_teto
    """),
    ("Periodo_Recesso", """
        INSERT INTO Periodo_Recesso (dataInicio, dataFim, ano)
        SELECT dataInicio::DATE, dataFim::DATE, ano::INTEGER
        FROM stg_recesso
    """),
    ("Mandato", """
        -- Legislatura 57. Cada Entrada abre um mandato; a primeira Saída antes da próxima
        -- Entrada o fecha. Saídas seguidas (licenças renovadas) não abrem novos períodos.
        INSERT INTO Mandato (idDeputado, dataInicio, dataFim, siglaUF)
        WITH movimento AS (
            SELECT idDeputado::INTEGER AS idDeputado, dataHora::TIMESTAMP AS dataHora, siglaUf,
                   CASE WHEN descricaoStatus LIKE '%Entrada%' THEN 'E' ELSE 'S' END AS tipo
            FROM stg_historico
            WHERE idLegislatura::INTEGER = 57
              AND (descricaoStatus LIKE '%Entrada%' OR descricaoStatus LIKE '%Saída%')
        ),
        entrada AS (
            SELECT idDeputado, dataHora, siglaUf,
                   LEAD(dataHora) OVER (PARTITION BY idDeputado ORDER BY dataHora) AS proximaEntrada
            FROM movimento
            WHERE tipo = 'E'
        )
        SELECT e.idDeputado, e.dataHora,
               (SELECT MIN(s.dataHora) FROM movimento s
                WHERE s.tipo = 'S' AND s.idDeputado = e.idDeputado AND s.dataHora > e.dataHora
                  AND (e.proximaEntrada IS NULL OR s.dataHora < e.proximaEntrada)),
               NULLIF(e.siglaUf, '')
        FROM entrada e
        WHERE e.idDeputado IN (SELECT idDeputado FROM Deputado)
    """),
    ("Filiacao_Partidaria", """
        -- Legislatura 57: partido no início da legislatura mais cada alteração de partido.
        -- Registros seguidos com o mesmo partido são o mesmo fato e entram uma vez.
        -- A filiação termina quando começa a seguinte.
        INSERT INTO Filiacao_Partidaria (idDeputado, dataInicio, dataFim, siglaPartidoEpoca, idPartido)
        WITH filiacao AS (
            SELECT idDeputado::INTEGER AS idDeputado, dataHora::TIMESTAMP AS dataHora, siglaPartido,
                   id_da_uri(uriPartido) AS idPartido
            FROM stg_historico
            WHERE idLegislatura::INTEGER = 57
              AND NULLIF(uriPartido, '') IS NOT NULL
              AND (descricaoStatus LIKE '%Partido no início da legislatura%'
                   OR descricaoStatus LIKE '%Alteração de partido%')
        ),
        ordenada AS (
            SELECT *, LAG(idPartido) OVER (PARTITION BY idDeputado ORDER BY dataHora) AS anterior
            FROM filiacao
        ),
        unica AS (
            SELECT * FROM ordenada WHERE anterior IS NULL OR anterior <> idPartido
        )
        SELECT idDeputado, dataHora,
               LEAD(dataHora) OVER (PARTITION BY idDeputado ORDER BY dataHora),
               siglaPartido, idPartido
        FROM unica
        WHERE idDeputado IN (SELECT idDeputado FROM Deputado)
    """),
    ("Presenca_Evento", """
        -- Ficam de fora presenças em eventos que não estão em eventos-YYYY.json.
        INSERT INTO Presenca_Evento (idEvento, idDeputado)
        SELECT DISTINCT idEvento::INTEGER, idDeputado::INTEGER
        FROM stg_presenca
        WHERE idEvento::INTEGER IN (SELECT idEvento FROM Evento)
          AND idDeputado::INTEGER IN (SELECT idDeputado FROM Deputado)
    """),
    ("Membro_Orgao", """
        -- Ficam de fora órgãos ausentes de orgaos.json. Quando o mesmo vínculo aparece
        -- aberto e fechado, fica a data de fim informada.
        INSERT INTO Membro_Orgao (idOrgao, idDeputado, cargo, dataInicio, dataFim)
        SELECT idOrgao, idDeputado, cargo, dataInicio, MAX(dataFim)
        FROM (
            SELECT id_da_uri(uriOrgao) AS idOrgao, id_da_uri(uriDeputado) AS idDeputado,
                   cargo, dataInicio::DATE AS dataInicio, NULLIF(dataFim, '')::DATE AS dataFim
            FROM stg_membro_orgao
        ) m
        WHERE idOrgao IN (SELECT idOrgao FROM Orgao)
          AND idDeputado IN (SELECT idDeputado FROM Deputado)
        GROUP BY idOrgao, idDeputado, cargo, dataInicio
    """),
    ("Evento_Orgao", """
        -- Ficam de fora eventos e órgãos ausentes dos arquivos principais.
        INSERT INTO Evento_Orgao (idEvento, idOrgao)
        SELECT DISTINCT idEvento::INTEGER, idOrgao::INTEGER
        FROM stg_evento_orgao
        WHERE idEvento::INTEGER IN (SELECT idEvento FROM Evento)
          AND idOrgao::INTEGER IN (SELECT idOrgao FROM Orgao)
    """),
    ("Autoria", """
        -- Só autores que são deputados; ficam de fora proposições ausentes dos arquivos.
        INSERT INTO Autoria (idProposicao, ordemAssinatura, idDeputado, proponente)
        SELECT DISTINCT idProposicao::INTEGER, ordemAssinatura::INTEGER, id_da_uri(uriAutor),
               proponente::BOOLEAN
        FROM stg_autoria
        WHERE uriAutor LIKE '%/deputados/%'
          AND idProposicao::INTEGER IN (SELECT idProposicao FROM Proposicao)
          AND id_da_uri(uriAutor) IN (SELECT idDeputado FROM Deputado)
    """),
]


# ---------------------------------------------------------------------------
# Conferência
# ---------------------------------------------------------------------------

CONFERENCIA = [
    ("Despesas sem deputado (lideranças e legislatura anterior)",
     "SELECT COUNT(*) FROM Despesa WHERE idDeputado IS NULL"),
    ("Despesas sem fornecedor (sem CPF/CNPJ válido)",
     "SELECT COUNT(*) FROM Despesa WHERE cnpjCPF IS NULL"),
    ("Despesas sem data de emissão",
     "SELECT COUNT(*) FROM Despesa WHERE dataEmissao IS NULL"),
    ("Presenças descartadas (evento ausente)",
     "SELECT COUNT(*) FROM stg_presenca WHERE idEvento::INTEGER NOT IN (SELECT idEvento FROM Evento)"),
    ("Órgãos de eventos descartados (evento ausente)",
     "SELECT COUNT(*) FROM stg_evento_orgao WHERE idEvento::INTEGER NOT IN (SELECT idEvento FROM Evento)"),
    ("Órgãos de eventos descartados (órgão ausente)",
     "SELECT COUNT(*) FROM stg_evento_orgao WHERE idOrgao::INTEGER NOT IN (SELECT idOrgao FROM Orgao)"),
    ("Eventos sem órgão após a carga",
     "SELECT COUNT(*) FROM Evento WHERE idEvento NOT IN (SELECT idEvento FROM Evento_Orgao)"),
    ("Membros de órgão descartados (órgão ausente)",
     "SELECT COUNT(*) FROM stg_membro_orgao WHERE id_da_uri(uriOrgao) NOT IN (SELECT idOrgao FROM Orgao)"),
    ("Autorias de quem não é deputado (fora do modelo)",
     "SELECT COUNT(*) FROM stg_autoria WHERE uriAutor NOT LIKE '%/deputados/%'"),
    ("Autorias de deputados descartadas (proposição ausente)",
     "SELECT COUNT(*) FROM stg_autoria WHERE uriAutor LIKE '%/deputados/%' "
     "AND idProposicao::INTEGER NOT IN (SELECT idProposicao FROM Proposicao)"),
    ("Mandatos em aberto (sem saída registrada)",
     "SELECT COUNT(*) FROM Mandato WHERE dataFim IS NULL"),
    ("Deputados da 57ª legislatura sem mandato",
     "SELECT COUNT(*) FROM Deputado WHERE cpf IS NOT NULL "
     "AND idDeputado NOT IN (SELECT idDeputado FROM Mandato)"),
]


# ---------------------------------------------------------------------------
# Bancos
# ---------------------------------------------------------------------------

class Postgres:
    def __init__(self):
        self.nome = f"PostgreSQL, banco {NOME_BANCO}"
        self.psycopg2 = importar_psycopg2()

    def abrir(self):
        try:
            con = conectar_postgres("postgres")
            con.autocommit = True
            with con.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (NOME_BANCO,))
                if cur.fetchone() is None:
                    cur.execute(f'CREATE DATABASE "{NOME_BANCO}"')
                    print(f"Banco {NOME_BANCO} criado.")
            con.close()
            self.con = conectar_postgres()
        except self.psycopg2.OperationalError as erro:
            sys.exit(f"Não consegui conectar ao PostgreSQL: {erro}".strip())
        # Uma transação só: o DDL do PostgreSQL também é transacional.
        self.cur = self.con.cursor()
        self.cur.execute(FUNCOES)

    def executar(self, sql):
        self.cur.execute(sql)
        return self.cur.rowcount

    def script(self, sql):
        self.cur.execute(sql)

    def valor(self, sql):
        self.cur.execute(sql)
        return self.cur.fetchone()[0]

    def copiar(self, tabela, colunas, linhas):
        buffer = io.StringIO()
        for linha in linhas:
            buffer.write("\t".join(para_copy(v) for v in linha) + "\n")
        buffer.seek(0)
        self.cur.copy_expert(f"COPY {tabela} ({', '.join(colunas)}) FROM STDIN", buffer)

    def concluir(self):
        self.con.commit()
        self.con.autocommit = True
        self.con.cursor().execute("ANALYZE")
        self.con.close()

    def desfazer(self):
        if getattr(self, "con", None):
            self.con.rollback()
            self.con.close()


def para_copy(valor):
    """Valor no formato de texto do COPY: \\N é nulo, barras e quebras são escapadas."""
    if valor is None:
        return r"\N"
    return (str(valor).replace("\\", "\\\\").replace("\t", "\\t")
            .replace("\n", "\\n").replace("\r", "\\r"))


# Conversões de tipo no SQLite. Datas e horários ficam como texto ISO
# (AAAA-MM-DD e AAAA-MM-DD HH:MM:SS), que se compara na ordem certa.
TIPOS_SQLITE = {
    "INTEGER": "CAST({} AS INTEGER)",
    "BIGINT": "CAST({} AS INTEGER)",
    "NUMERIC": "CAST({} AS REAL)",
    "BOOLEAN": "CAST({} AS INTEGER)",
    "TIMESTAMP": "datetime({})",
    "DATE": "date({})",
}


def para_sqlite(sql):
    """Traduz o SQL de carga e o DDL do esquema para o SQLite."""
    # Conversões: coluna::TIPO e NULLIF(...)::TIPO
    sql = re.sub(r"(NULLIF\([^()]*\)|[\w.]+)::(\w+)",
                 lambda m: TIPOS_SQLITE[m[2]].format(m[1]), sql)
    sql = sql.replace('COLLATE "C"', "COLLATE BINARY")
    # DDL: o SQLite não tem CASCADE no DROP nem IDENTITY. Uma coluna INTEGER que é
    # a chave primária sozinha já é numerada automaticamente.
    sql = re.sub(r"^(DROP TABLE IF EXISTS \w+) CASCADE;", r"\1;", sql, flags=re.MULTILINE)
    sql = sql.replace("BIGINT GENERATED ALWAYS AS IDENTITY", "INTEGER")
    sql = sql.replace("char_length(", "length(")
    sql = re.sub(r"(\w+) ~ '\^\[0-9\]\+\$'", r"(\1 <> '' AND \1 NOT GLOB '*[^0-9]*')", sql)
    sobra = re.search(r"::|\s~\s|GENERATED|char_length", sql)
    if sobra:
        sys.exit(f"O SQL usa algo que a tradução para SQLite não cobre: {sobra[0]!r}")
    return sql


class SQLite:
    def __init__(self):
        self.nome = f"SQLite, {ARQUIVO_SQLITE.relative_to(RAIZ).as_posix()}"
        self.arquivo = ARQUIVO_SQLITE.with_name("camara.carga.db")

    def abrir(self):
        self.arquivo.unlink(missing_ok=True)
        self.con = sqlite3.connect(self.arquivo)
        # Arquivo novo, descartado se a carga falhar: não precisa de diário.
        self.con.execute("PRAGMA journal_mode = OFF")
        self.con.execute("PRAGMA synchronous = OFF")
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.create_function("so_digitos", 1, so_digitos, deterministic=True)
        self.con.create_function("id_da_uri", 1, id_da_uri, deterministic=True)

    def executar(self, sql):
        return self.con.execute(para_sqlite(sql)).rowcount

    def script(self, sql):
        self.con.executescript(para_sqlite(sql))

    def valor(self, sql):
        return self.con.execute(para_sqlite(sql)).fetchone()[0]

    def copiar(self, tabela, colunas, linhas):
        marcadores = ", ".join("?" * len(colunas))
        self.con.executemany(f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES ({marcadores})",
                             linhas)

    def concluir(self):
        self.con.commit()
        self.con.execute("ANALYZE")
        self.con.close()
        try:
            os.replace(self.arquivo, ARQUIVO_SQLITE)
        except PermissionError:
            sys.exit(f"Não consegui substituir {ARQUIVO_SQLITE.name}: algum programa está com ele "
                     "aberto (um visualizador de SQLite, por exemplo). Feche e rode de novo.")

    def desfazer(self):
        if getattr(self, "con", None):
            self.con.close()
        self.arquivo.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------

def formatar(n):
    return f"{n:,}".replace(",", ".")


def popular(banco):
    print("Etapa 1: tabelas de apoio")
    carregar_apoio(banco)

    print("Etapa 2: tabelas finais")
    banco.script(ESQUEMA.read_text(encoding="utf-8"))
    for tabela, sql in CARGA:
        print(f"  {tabela:<22} {formatar(banco.executar(sql)):>9} linhas")
    banco.script(INDICES)

    print("Conferência")
    for descricao, sql in CONFERENCIA:
        print(f"  {descricao:<56} {formatar(banco.valor(sql)):>9}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    argumentos = sys.argv[1:]
    if any(a != "--postgres" for a in argumentos):
        sys.exit("Uso: python docs/2va/phase01/popular_banco.py [--postgres]")
    inicio = time.perf_counter()

    banco = Postgres() if "--postgres" in argumentos else SQLite()
    print(f"Destino: {banco.nome}")
    try:
        banco.abrir()
        popular(banco)
        banco.concluir()
    except BaseException:
        banco.desfazer()
        raise
    print(f"Banco populado ({time.perf_counter() - inicio:.0f} s).")


if __name__ == "__main__":
    main()
