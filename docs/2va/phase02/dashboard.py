"""Dashboard local do projeto, lido direto do banco.

Uso:
    python docs/2va/phase02/dashboard.py              # SQLite (docs/2va/phase01/camara.db)
    python docs/2va/phase02/dashboard.py --postgres   # PostgreSQL

Abre o navegador em http://127.0.0.1:8000. Se o banco ainda não foi populado, a
página mostra só o botão para popular o banco, que roda o
docs/2va/phase01/popular_banco.py com o
mesmo banco. No PostgreSQL, a conexão é a mesma do popular_banco.py (variáveis
PGHOST, PGPORT, PGUSER e PGPASSWORD) e precisa do psycopg2; no SQLite, só a
biblioteca padrão.
"""

import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PASTA = Path(__file__).resolve().parent
PAGINA = PASTA / "dashboard.html"


def achar_script_carga():
    """O popular_banco.py fica em docs/2va/phase01 do repositório. Procura subindo a partir
    desta pasta, para o dashboard funcionar em qualquer lugar do repositório (ou ao lado dele)."""
    relativo = Path("docs", "2va", "phase01", "popular_banco.py")
    for pasta in (PASTA, *PASTA.parents):
        for candidato in (pasta / "popular_banco.py", pasta / relativo, pasta / "repo" / relativo):
            if candidato.is_file():
                return candidato
    sys.exit(f"Não achei o {relativo.as_posix()}. Rode o dashboard de dentro do repositório.")


SCRIPT_CARGA = achar_script_carga()

sys.path.insert(0, str(SCRIPT_CARGA.parent))
import popular_banco as pb  # noqa: E402

# Fornecedores com CNPJ de mentira (000000000000xx): telefone funcional, ramal, Correios etc.
CNPJ_INTERNO = "000000000000%"

POSTGRES = False            # main() liga com --postgres
ERROS_BANCO = (sqlite3.Error,)
psycopg2 = None


def usar_postgres():
    global POSTGRES, ERROS_BANCO, psycopg2, RealDictCursor
    psycopg2 = pb.importar_psycopg2()
    from psycopg2.extensions import DECIMAL, new_type, register_type
    from psycopg2.extras import RealDictCursor
    # NUMERIC chega como float, que é o que o JSON da página usa.
    register_type(new_type(DECIMAL.values, "NUMERIC_FLOAT", lambda v, c: None if v is None else float(v)))
    POSTGRES, ERROS_BANCO = True, (sqlite3.Error, psycopg2.Error)


# ---------------------------------------------------------------------------
# Carga do banco (popular_banco.py rodando em segundo plano)
# ---------------------------------------------------------------------------

class Carga:
    def __init__(self):
        self.trava = threading.Lock()
        self.processo = None
        self.log = []
        self.codigo = None

    def rodando(self):
        return self.processo is not None and self.processo.poll() is None

    def iniciar(self):
        with self.trava:
            if self.rodando():
                return False
            self.log, self.codigo = [], None
            ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
            self.processo = subprocess.Popen(
                [sys.executable, "-u", str(SCRIPT_CARGA), *(["--postgres"] if POSTGRES else [])],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", env=ambiente,
            )
            threading.Thread(target=self._acompanhar, args=(self.processo,), daemon=True).start()
            return True

    def _acompanhar(self, processo):
        for linha in processo.stdout:
            self.log.append(linha.rstrip())
        self.codigo = processo.wait()
        cache.clear()

    def estado(self):
        return {
            **situacao_banco(),
            "populando": self.rodando(),
            "codigo": self.codigo,
            "log": self.log[-300:],
        }


carga = Carga()
cache = {}


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------
# Escritas para os dois bancos. O que muda: parâmetros (:nome no SQLite,
# %(nome)s no psycopg2), coluna::DATE (date(coluna) no SQLite) e a lista de meses.

def conectar():
    if POSTGRES:
        con = pb.conectar_postgres()
        con.set_session(readonly=True, autocommit=True)
        return con
    return sqlite3.connect(f"{pb.ARQUIVO_SQLITE.as_uri()}?mode=ro", uri=True)


def linhas(con, sql, parametros=None):
    if POSTGRES:
        if parametros is not None:  # com parâmetros, o psycopg2 lê % como marcador
            sql = re.sub(r"(?<![:\w]):(\w+)", r"%(\1)s", sql.replace("%", "%%"))
        with con.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, parametros)
            return [dict(r) for r in cur]
    cur = con.execute(re.sub(r"([\w.]+)::DATE", r"date(\1)", sql), parametros or {})
    nomes = [c[0] for c in cur.description]
    return [dict(zip(nomes, r)) for r in cur]


def situacao_banco():
    """Se o banco já foi populado. Durante a carga não consulta, para não esperar pelas travas dela."""
    if not POSTGRES:
        # A carga grava num arquivo à parte e só no fim o renomeia para camara.db.
        arquivo = pb.ARQUIVO_SQLITE
        existe = arquivo.exists() and not carga.rodando()
        antigo = False
        if existe:
            with closing(conectar()) as con:
                colunas = {c[1] for c in con.execute("PRAGMA table_info(despesa)")}
            antigo = bool(colunas) and "data_emissao" not in colunas
        return {"motor": "SQLite", "nome": arquivo.relative_to(pb.RAIZ).as_posix(), "banco": existe and not antigo,
                "antigo": antigo,
                "criado": time.strftime("%d/%m/%Y %H:%M", time.localtime(arquivo.stat().st_mtime))
                if existe else None, "erro": None}

    situacao = {"motor": "PostgreSQL", "nome": pb.NOME_BANCO, "banco": False, "criado": None, "erro": None, "antigo": False}
    if carga.rodando():
        return situacao
    try:
        con = conectar()
    except psycopg2.OperationalError as erro:
        try:  # o servidor responde, só o banco ainda não existe?
            pb.conectar_postgres("postgres").close()
        except psycopg2.OperationalError:
            situacao["erro"] = str(erro).strip()
        return situacao
    with closing(con), con.cursor() as cur:
        cur.execute("SELECT to_regclass('despesa') IS NOT NULL")
        if cur.fetchone()[0]:
            cur.execute("SELECT NOT EXISTS (SELECT 1 FROM information_schema.columns "
                        "WHERE table_name = 'despesa' AND column_name = 'data_emissao')")
            if cur.fetchone()[0]:  # banco de antes do snake_case
                situacao["antigo"] = True
                return situacao
            cur.execute("SELECT EXISTS (SELECT 1 FROM despesa), "
                        "(SELECT last_analyze FROM pg_stat_user_tables WHERE relname = 'despesa')")
            situacao["banco"], analisado = cur.fetchone()
            if analisado:  # o ANALYZE do fim da carga marca quando ela terminou
                situacao["criado"] = analisado.astimezone().strftime("%d/%m/%Y %H:%M")
    return situacao


# Sessões deliberativas do Plenário que aconteceram: é o evento em que todo deputado é esperado.
SESSOES = """
    SELECT e.id_evento, e.data_hora_inicio
    FROM Evento e
    JOIN Evento_Orgao eo ON eo.id_evento = e.id_evento
    JOIN Orgao o ON o.id_orgao = eo.id_orgao
    WHERE o.sigla = 'PLEN' AND e.descricao_tipo = 'Sessão Deliberativa'
      AND e.situacao NOT LIKE 'Cancelada%'
"""

# Leis aprovadas: PL, PLP e PEC com situação "Transformado em Norma Jurídica" (1140).
LEIS = """
    SELECT id_proposicao FROM Proposicao
    WHERE id_situacao = 1140 AND sigla_tipo IN ('PL', 'PLP', 'PEC')
"""

# Meses da legislatura (m) com o início do mês seguinte (prox), até :fim.
MESES = {
    "postgres": """
    SELECT g.m::DATE AS m, (g.m + INTERVAL '1 month')::DATE AS prox
    FROM generate_series(DATE '2023-02-01', :fim::DATE, INTERVAL '1 month') AS g(m)""",
    "sqlite": """
    SELECT '2023-02-01' AS m, date('2023-02-01', '+1 month') AS prox
    UNION ALL
    SELECT prox, date(prox, '+1 month') FROM meses WHERE prox <= :fim""",
}

# Uma linha por deputado com mandato na 57ª legislatura.
POR_DEPUTADO = f"""
WITH RECURSIVE
meses AS ({{meses}}
),
mes_deputado AS (       -- meses em que o deputado esteve no mandato, ao menos em parte
    SELECT ma.id_deputado, me.m, MAX(ma.sigla_uf) AS uf
    FROM Mandato ma
    JOIN meses me ON ma.data_inicio < me.prox AND (ma.data_fim IS NULL OR ma.data_fim >= me.m)
    GROUP BY ma.id_deputado, me.m
),
cota AS (               -- teto da UF vigente em cada mês de mandato
    SELECT md.id_deputado, MAX(md.uf) AS uf, COUNT(*) AS meses,
           SUM((SELECT t.valor_mensal FROM Teto_CEAP t
                WHERE t.sigla_uf = md.uf AND t.vigencia_inicio <= md.m
                ORDER BY t.vigencia_inicio DESC LIMIT 1)) AS cota
    FROM mes_deputado md
    GROUP BY md.id_deputado
),
gasto AS (              -- janeiro de 2023 ainda é da legislatura anterior
    SELECT id_deputado, SUM(valor_liquido) AS gasto, COUNT(*) AS despesas
    FROM Despesa
    WHERE id_deputado IS NOT NULL AND ano * 100 + mes >= 202302
    GROUP BY id_deputado
),
sessao AS ({SESSOES}),
presenca AS (
    SELECT ma.id_deputado,
           COUNT(DISTINCT s.id_evento) AS sessoes,
           COUNT(DISTINCT CASE WHEN pe.id_deputado IS NOT NULL THEN s.id_evento END) AS presentes
    FROM Mandato ma
    JOIN sessao s ON s.data_hora_inicio >= ma.data_inicio
                 AND (ma.data_fim IS NULL OR s.data_hora_inicio <= ma.data_fim)
    LEFT JOIN Presenca_Evento pe ON pe.id_evento = s.id_evento AND pe.id_deputado = ma.id_deputado
    GROUP BY ma.id_deputado
),
eventos AS (
    SELECT id_deputado, COUNT(*) AS eventos FROM Presenca_Evento GROUP BY id_deputado
),
lei AS ({LEIS}),
leis AS (
    SELECT a.id_deputado, COUNT(DISTINCT a.id_proposicao) AS leis
    FROM Autoria a JOIN lei ON lei.id_proposicao = a.id_proposicao
    WHERE a.proponente
    GROUP BY a.id_deputado
)
SELECT d.id_deputado AS id, d.nome, c.uf,
       (SELECT f.sigla_partido_epoca FROM Filiacao_Partidaria f
        WHERE f.id_deputado = d.id_deputado ORDER BY f.data_inicio DESC LIMIT 1) AS partido,
       c.meses, ROUND(c.cota, 2) AS cota,
       ROUND(COALESCE(g.gasto, 0), 2) AS gasto, COALESCE(g.despesas, 0) AS despesas,
       COALESCE(p.sessoes, 0) AS sessoes, COALESCE(p.presentes, 0) AS presentes,
       COALESCE(ev.eventos, 0) AS eventos, COALESCE(l.leis, 0) AS leis
FROM cota c
JOIN Deputado d ON d.id_deputado = c.id_deputado
LEFT JOIN gasto g ON g.id_deputado = c.id_deputado
LEFT JOIN presenca p ON p.id_deputado = c.id_deputado
LEFT JOIN eventos ev ON ev.id_deputado = c.id_deputado
LEFT JOIN leis l ON l.id_deputado = c.id_deputado
ORDER BY d.nome
"""


TABELAS = ["deputado", "partido", "fornecedor", "orgao", "evento", "proposicao", "teto_ceap",
           "periodo_recesso", "despesa", "mandato", "filiacao_partidaria", "presenca_evento",
           "membro_orgao", "evento_orgao", "autoria"]

# Fornecedores com mais deputados (no recesso, no total) ou que mais concentram o valor no recesso.
RECESSO = "r.data_inicio IS NOT NULL"
FORNECEDORES = f"""
SELECT f.cnpj_cpf AS cnpj, f.nome_fornecedor AS nome,
       COUNT(DISTINCT d.id_deputado) AS deputados,
       COUNT(DISTINCT CASE WHEN {RECESSO} THEN d.id_deputado END) AS dep_recesso,
       COUNT(*) AS despesas,
       ROUND(SUM(d.valor_liquido), 2) AS valor,
       ROUND(SUM(CASE WHEN {RECESSO} THEN d.valor_liquido ELSE 0 END), 2) AS valor_recesso
FROM Despesa d
JOIN Fornecedor f ON f.cnpj_cpf = d.cnpj_cpf
LEFT JOIN Periodo_Recesso r ON d.data_emissao::DATE BETWEEN r.data_inicio AND r.data_fim
WHERE d.id_deputado IS NOT NULL
  AND f.cnpj_cpf NOT LIKE :interno   -- códigos internos da Câmara (ramal, celular funcional)
  {{filtro}}
GROUP BY f.cnpj_cpf, f.nome_fornecedor
{{ordem}}
LIMIT 40"""

ORDENS = {
    "recesso": "ORDER BY dep_recesso DESC, valor DESC",
    "total": "ORDER BY deputados DESC, valor DESC",
    # Só quem atendeu ao menos 5 deputados no recesso, para não listar notas avulsas.
    "concentracao": f"""HAVING COUNT(DISTINCT CASE WHEN {RECESSO} THEN d.id_deputado END) >= 5
   AND SUM(d.valor_liquido) > 0
ORDER BY SUM(CASE WHEN {RECESSO} THEN d.valor_liquido ELSE 0 END) / SUM(d.valor_liquido) DESC""",
}

# Partidos diferentes (o partido do deputado na data da nota) entre os pagamentos no recesso.
PARTIDOS_RECESSO = """
SELECT COUNT(DISTINCT x.partido) AS partidos FROM (
    SELECT (SELECT fp.sigla_partido_epoca FROM Filiacao_Partidaria fp
            WHERE fp.id_deputado = d.id_deputado AND fp.data_inicio::DATE <= d.data_emissao::DATE
            ORDER BY fp.data_inicio DESC LIMIT 1) AS partido
    FROM Despesa d
    JOIN Periodo_Recesso r ON d.data_emissao::DATE BETWEEN r.data_inicio AND r.data_fim
    WHERE d.cnpj_cpf = :cnpj AND d.id_deputado IS NOT NULL
) x"""


def dados_gerais():
    with closing(conectar()) as con:
        tabelas = {t: linhas(con, f"SELECT COUNT(*) AS n FROM {t}")[0]["n"] for t in TABELAS}
        teto = linhas(con, """
            SELECT MIN(valor_mensal) AS min, MAX(valor_mensal) AS max FROM Teto_CEAP
            WHERE vigencia_inicio = (SELECT MAX(vigencia_inicio) FROM Teto_CEAP)""")[0]
        ultimo = linhas(con, "SELECT ano, mes FROM Despesa ORDER BY ano DESC, mes DESC LIMIT 1")[0]
        fim = f"{ultimo['ano']:04d}-{ultimo['mes']:02d}-01"
        consulta = POR_DEPUTADO.format(meses=MESES["postgres" if POSTGRES else "sqlite"])
        deputados = linhas(con, consulta, {"fim": fim})
        resumo = linhas(con, f"""
            SELECT COUNT(*) AS despesas, ROUND(SUM(valor_liquido), 2) AS total,
                   COUNT(*) FILTER (WHERE id_deputado IS NULL) AS sem_deputado,
                   (SELECT COUNT(*) FROM Fornecedor) AS fornecedores,
                   (SELECT COUNT(*) FROM ({SESSOES}) s) AS sessoes,
                   (SELECT COUNT(*) FROM Evento WHERE situacao NOT LIKE 'Cancelada%') AS eventos,
                   (SELECT COUNT(DISTINCT a.id_proposicao) FROM Autoria a
                    WHERE a.proponente AND a.id_proposicao IN ({LEIS})) AS leis,
                   (SELECT COUNT(*) FROM ({LEIS}) l) AS leis_todas,
                   MIN(ano * 100 + mes) AS de, MAX(ano * 100 + mes) AS ate
            FROM Despesa""")[0]
        mensal = linhas(con, """
            SELECT ano, mes, ROUND(SUM(valor_liquido), 2) AS valor, COUNT(*) AS despesas
            FROM Despesa GROUP BY ano, mes ORDER BY ano, mes""")
        categorias = linhas(con, """
            SELECT descricao, ROUND(SUM(valor_liquido), 2) AS valor, COUNT(*) AS despesas
            FROM Despesa GROUP BY descricao ORDER BY valor DESC""")
        recessos = linhas(con, """
            SELECT data_inicio AS "dataInicio", data_fim AS "dataFim"
            FROM Periodo_Recesso ORDER BY data_inicio""")
    return {
        "resumo": resumo, "mensal": mensal, "categorias": categorias,
        "recessos": recessos, "deputados": deputados, "tabelas": tabelas, "teto": teto,
        "consultas": {
            "p1": POR_DEPUTADO.format(meses=MESES["postgres"]).strip(),
            "p2": FORNECEDORES.format(filtro="", ordem=ORDENS["recesso"]).strip()
                  + "\n\n-- partidos diferentes no recesso, para cada fornecedor da lista\n"
                  + PARTIDOS_RECESSO.strip(),
            "p3": f"-- leis aprovadas (PL, PLP e PEC transformados em norma jurídica)\n{LEIS.strip()}\n\n"
                  "-- leis com ao menos um deputado como autor\n"
                  f"SELECT COUNT(DISTINCT a.id_proposicao) FROM Autoria a\nWHERE a.proponente AND a.id_proposicao IN ({LEIS.strip()});\n\n"
                  "-- o gasto e as leis de cada deputado vêm da mesma consulta da pergunta 1 (CTEs gasto e leis)",
        },
    }


def fornecedores(categoria, ordem):
    filtro, parametros = "", {"interno": CNPJ_INTERNO}
    if categoria:
        filtro, parametros["cat"] = "AND d.descricao = :cat", categoria
    sql = FORNECEDORES.format(filtro=filtro, ordem=ORDENS.get(ordem, ORDENS["recesso"]))
    with closing(conectar()) as con:
        resultado = linhas(con, sql, parametros)
        for linha in resultado:
            linha["categoria"] = linhas(con, """
                SELECT descricao FROM Despesa WHERE cnpj_cpf = :cnpj
                GROUP BY descricao ORDER BY COUNT(*) DESC LIMIT 1""", {"cnpj": linha["cnpj"]})[0]["descricao"]
            linha["partidos"] = linhas(con, PARTIDOS_RECESSO, {"cnpj": linha["cnpj"]})[0]["partidos"]
    return resultado


def em_cache(chave, funcao, *argumentos):
    if chave not in cache:
        cache[chave] = funcao(*argumentos)
    return cache[chave]


# ---------------------------------------------------------------------------
# Servidor
# ---------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    def responder(self, corpo, tipo="application/json; charset=utf-8", status=200):
        if not isinstance(corpo, bytes):
            corpo = json.dumps(corpo, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        url = urlparse(self.path)
        consulta = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if url.path in ("/", "/dashboard.html"):
                self.responder(PAGINA.read_bytes(), "text/html; charset=utf-8")
            elif url.path == "/api/estado":
                self.responder(carga.estado())
            elif url.path == "/api/dados":
                self.exigir_banco() or self.responder(em_cache("gerais", dados_gerais))
            elif url.path == "/api/fornecedores":
                categoria, ordem = consulta.get("categoria", ""), consulta.get("ordem", "recesso")
                self.exigir_banco() or self.responder(
                    em_cache(("forn", categoria, ordem), fornecedores, categoria, ordem))
            else:
                self.responder({"erro": "Endereço não encontrado."}, status=404)
        except ERROS_BANCO as erro:
            self.responder({"erro": f"Erro ao ler o banco: {erro}"}, status=500)

    def do_POST(self):
        if urlparse(self.path).path != "/api/popular":
            return self.responder({"erro": "Endereço não encontrado."}, status=404)
        situacao = situacao_banco()
        if situacao["erro"]:
            return self.responder({"erro": situacao["erro"]}, status=503)
        if situacao["banco"]:
            return self.responder({"erro": "O banco já foi populado."}, status=409)
        carga.iniciar()
        self.responder(carga.estado())

    def exigir_banco(self):
        if situacao_banco()["banco"]:
            return False
        self.responder({"erro": "O banco ainda não foi populado."}, status=409)
        return True

    def log_message(self, formato, *argumentos):
        pass


class Servidor(ThreadingHTTPServer):
    # No Windows, SO_REUSEADDR deixa um segundo dashboard abrir na mesma porta sem erro.
    allow_reuse_address = os.name != "nt"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    argumentos = sys.argv[1:]
    if any(a != "--postgres" for a in argumentos):
        sys.exit("Uso: python docs/2va/phase02/dashboard.py [--postgres]")
    if "--postgres" in argumentos:
        usar_postgres()
    servidor = None
    for porta in range(8000, 8020):
        try:
            servidor = Servidor(("127.0.0.1", porta), Handler)
            break
        except OSError:
            continue
    if servidor is None:
        sys.exit("Nenhuma porta livre entre 8000 e 8019.")
    endereco = f"http://127.0.0.1:{servidor.server_port}"
    banco = situacao_banco()
    if banco["erro"]:
        situacao = f"sem conexão com o PostgreSQL: {banco['erro']}"
    else:
        situacao = ("populado" if banco["banco"] else
                    "criado por uma versão anterior, a página oferece popular de novo" if banco.get("antigo") else
                    "vazio, a página oferece a carga")
    print(f"Dashboard em {endereco} ({banco['motor']}, {banco['nome']}: {situacao}). Ctrl+C encerra.")
    if banco["banco"]:  # adianta as consultas mais pesadas enquanto o navegador abre
        def aquecer():
            try:
                em_cache("gerais", dados_gerais)
                em_cache(("forn", "", "recesso"), fornecedores, "", "recesso")
                em_cache(("forn", "", "concentracao"), fornecedores, "", "concentracao")
            except ERROS_BANCO:
                pass
        threading.Thread(target=aquecer, daemon=True).start()
    webbrowser.open(endereco)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")


if __name__ == "__main__":
    main()
