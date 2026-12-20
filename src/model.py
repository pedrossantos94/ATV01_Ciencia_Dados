import shutil
from pathlib import Path

import duckdb

# Constrói a camada gold (modelo estrela) a partir da trusted, confere e grava.
# Processo: contratar saúde. 
# Granularidade: uma linha por contrato publicado no PNCP.

PROJECT_ROOT = Path(__file__).parent.parent
DIR_TRUSTED = PROJECT_ROOT / "data" / "trusted"
DIR_GOLD = PROJECT_ROOT / "data" / "gold"

# Tabelas da trusted, carregadas como views com estes nomes
TABELAS_TRUSTED = {"contratos": DIR_TRUSTED / "contratos_saude.parquet"}

# Tabelas do desenho, na ordem em que são gravadas
TABELAS_GOLD = ["dim_data", "dim_municipio", "dim_fornecedor", "dim_categoria",
                "fato_contratos", "fato_municipio"]

# Para cada chave da fato: (nome, consulta que conta linhas da trusted sem par na dimensão)
CHAVES = [
    ("data", """SELECT COUNT(*) FROM contratos c
                LEFT JOIN dim_data d ON d.data = c.dataAssinatura::DATE
                WHERE d.data IS NULL"""),
    ("publicacao", """SELECT COUNT(*) FROM contratos c
                      LEFT JOIN dim_data d ON d.data = c.dataPublicacao::DATE
                      WHERE d.data IS NULL"""),
    ("municipio", """SELECT COUNT(*) FROM contratos c
                     LEFT JOIN dim_municipio m ON m.codigoIbge = c.codigoIbge
                     WHERE m.codigoIbge IS NULL"""),
    ("fornecedor", """SELECT COUNT(*) FROM contratos c
                      LEFT JOIN dim_fornecedor f ON f.niFornecedor = c.niFornecedor
                      WHERE f.niFornecedor IS NULL"""),
    ("categoria", """SELECT COUNT(*) FROM contratos c
                     LEFT JOIN dim_categoria k ON k.categoria = c.categoria
                     WHERE k.categoria IS NULL"""),
]

# Conferência das fatos contra a trusted: (o que, consulta na trusted, consulta no gold)
CONFERENCIA = [
    ("linhas de contratos", "SELECT COUNT(*) FROM contratos", "SELECT COUNT(*) FROM fato_contratos"),
    ("valor global", "SELECT ROUND(SUM(valorGlobal), 2) FROM contratos",
     "SELECT ROUND(SUM(valor_global), 2) FROM fato_contratos"),
]


def parar(mensagem):
    raise SystemExit(f"\nPAROU: {mensagem}\nNada foi gravado em data/gold/.")


def valor(con, sql):
    return con.sql(sql).fetchall()[0][0]


def uma_linha_por_membro(con, tabela, chave):
    linhas, distintos = con.sql(f"SELECT COUNT(*), COUNT(DISTINCT {chave}) FROM {tabela}").fetchall()[0]
    if linhas != distintos:
        parar(f"{tabela}: {linhas} linhas para {distintos} valores de {chave}")


def carregar_trusted(con):
    con.execute(f"CREATE VIEW contratos AS SELECT * FROM '{TABELAS_TRUSTED['contratos']}'")


def dimensoes(con):
    # Data: um dia por linha, cobrindo as duas datas do contrato (assinatura e publicação)
    con.execute("""
    CREATE TABLE dim_data AS
    SELECT dia::DATE AS data, year(dia) AS ano, month(dia) AS mes,
           isodow(dia) - 1 AS dia_semana -- 0 = segunda-feira
    FROM generate_series(
        (SELECT LEAST(MIN(dataAssinatura), MIN(dataPublicacao))::DATE FROM contratos),
        (SELECT GREATEST(MAX(dataAssinatura), MAX(dataPublicacao))::DATE FROM contratos),
        INTERVAL 1 DAY
    ) AS t(dia)
    """)

    # Município: população e porte ficam aqui, porque são da granularidade do município
    con.execute("""
    CREATE TABLE dim_municipio AS
    SELECT ROW_NUMBER() OVER (ORDER BY codigoIbge) AS municipio_sk,
           codigoIbge, municipio, uf, populacao_cidade AS populacao, porte_municipio AS porte
    FROM (SELECT DISTINCT codigoIbge, municipio, uf, populacao_cidade, porte_municipio FROM contratos)
    """)

    # Fornecedor: o mesmo CNPJ/CPF aparece com grafias diferentes do nome; fica uma só
    con.execute("""
    CREATE TABLE dim_fornecedor AS
    SELECT ROW_NUMBER() OVER (ORDER BY niFornecedor) AS fornecedor_sk,
           niFornecedor, MIN(nomeRazaoSocialFornecedor) AS nome_fornecedor,
           CASE WHEN length(niFornecedor) = 14 THEN 'PJ' ELSE 'PF' END AS tipo_pessoa
    FROM contratos
    GROUP BY niFornecedor
    """)

    con.execute("""
    CREATE TABLE dim_categoria AS
    SELECT ROW_NUMBER() OVER (ORDER BY categoria) AS categoria_sk, categoria,
           categoria IN ('Compras', 'Locação Imóveis', 'Alienação de bens móveis/imóveis') AS e_bem
    FROM (SELECT DISTINCT categoria FROM contratos)
    """)

    uma_linha_por_membro(con, "dim_data", "data")
    uma_linha_por_membro(con, "dim_municipio", "codigoIbge")
    uma_linha_por_membro(con, "dim_fornecedor", "niFornecedor")
    uma_linha_por_membro(con, "dim_categoria", "categoria")


def conferir_chaves(con):
    print("contratos da trusted sem linha na dimensão:")
    faltando = False
    for nome, sql in CHAVES:
        n = valor(con, sql)
        print(f"  {nome:<12}{n}")
        if n > 0:
            faltando = True
    if faltando:
        parar("há chave natural sem linha na dimensão (ver contagem acima)")


def fatos(con):
    # data é a da assinatura; data_publicacao é a que define o mês da coleta e do painel
    con.execute("""
    CREATE TABLE fato_contratos AS
    SELECT c.numeroControlePNCP, c.numeroContratoEmpenho, d.data,
           c.dataPublicacao::DATE AS data_publicacao,
           c.instrumento, -- dimensão degenerada: contrato, empenho, outros...
           m.municipio_sk, f.fornecedor_sk, k.categoria_sk,
           c.valorGlobal AS valor_global
    FROM contratos c
    LEFT JOIN dim_data d ON d.data = c.dataAssinatura::DATE
    LEFT JOIN dim_municipio m ON m.codigoIbge = c.codigoIbge
    LEFT JOIN dim_fornecedor f ON f.niFornecedor = c.niFornecedor
    LEFT JOIN dim_categoria k ON k.categoria = c.categoria
    ORDER BY c.numeroControlePNCP
    """)

    nulas = valor(con, """SELECT COUNT(*) FROM fato_contratos
                          WHERE data IS NULL OR data_publicacao IS NULL OR municipio_sk IS NULL
                             OR fornecedor_sk IS NULL OR categoria_sk IS NULL""")
    if nulas > 0:
        parar(f"fato_contratos tem {nulas} linhas com chave nula")


def agregada(con):
    # Pergunta: quanto cada município contratou no mês (base do per capita por porte).
    # Uma linha por município e mês de publicação (mes é o dia 1º). O per capita é razão,
    # calculado na consulta: valor_global / populacao.
    con.execute("""
    CREATE TABLE fato_municipio AS
    SELECT municipio_sk, date_trunc('month', data_publicacao)::DATE AS mes,
           COUNT(*) AS contratos, SUM(valor_global) AS valor_global
    FROM fato_contratos
    GROUP BY ALL
    ORDER BY municipio_sk, mes
    """)

    atomica = con.sql("SELECT COUNT(*), ROUND(SUM(valor_global), 2) FROM fato_contratos").fetchall()[0]
    resumo = con.sql("SELECT SUM(contratos), ROUND(SUM(valor_global), 2) FROM fato_municipio").fetchall()[0]
    print("\nfato agregada contra a fato atômica:      atômica        agregada")
    print(f"  contratos                       {atomica[0]:>15}{resumo[0]:>16}")
    print(f"  valor global                    {atomica[1]:>15.2f}{resumo[1]:>16.2f}")
    if atomica[0] != resumo[0] or atomica[1] != resumo[1]:
        parar("fato_municipio não bate com fato_contratos")


def conferir(con):
    print("\nconferência das fatos contra a trusted:  trusted            gold")
    ok = True
    for nome, sql_trusted, sql_gold in CONFERENCIA:
        t, g = valor(con, sql_trusted), valor(con, sql_gold)
        print(f"  {nome:<30}{t:>16}{g:>16}")
        if t != g:
            ok = False
    if not ok:
        parar("o gold não bate com a trusted")


def gravar(con):
    if DIR_GOLD.exists():
        shutil.rmtree(DIR_GOLD)
    DIR_GOLD.mkdir(parents=True)
    print("\ngravado em data/gold/:")
    for tabela in TABELAS_GOLD:
        caminho = DIR_GOLD / f"{tabela}.parquet"
        con.execute(f"COPY (SELECT * FROM {tabela}) TO '{caminho}' (FORMAT parquet)")
        relidas = valor(con, f"SELECT COUNT(*) FROM '{caminho}'")
        print(f"  {tabela:<18}{relidas:>6} linhas")


def main():
    con = duckdb.connect()
    carregar_trusted(con)
    dimensoes(con)
    conferir_chaves(con)
    fatos(con)
    conferir(con)
    agregada(con)
    gravar(con)


if __name__ == "__main__":
    main()
