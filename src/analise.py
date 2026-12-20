from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

# Confere na parte guardada (contratos publicados de 25 a 31/08/2026) as hipóteses
# H1, H2 e H3 da exploração (analises/exploracao.qmd, seção 5).
#
# Para cada comparação: a diferença, o intervalo de 95% por bootstrap e o p-valor por
# permutação, com mil sorteios e semente fixa. A parte explorada (1 a 24/08) é recalculada
# só como referência, porque foi ela que sugeriu as hipóteses e não confirma nada.
# O veredito de cada hipótese sai apenas da parte guardada.
#
# Quem decide: quem escolhe onde concentrar a fiscalização e o apoio às compras de saúde
# dos municípios (secretaria estadual de saúde ou tribunal de contas).

PROJECT_ROOT = Path(__file__).parent.parent
TRUSTED = PROJECT_ROOT / "data" / "trusted" / "contratos_saude.parquet"
SAIDA = PROJECT_ROOT / "analises" / "saidas" / "hipoteses.csv"

INICIO = "2026-08-01"  # julho está na trusted só para o painel, e não entra na análise
CORTE = "2026-08-25"  # a partir desta data de publicação, o contrato é da parte guardada
SEMENTE = 2026
RODADAS = 1000
INFINITO = float("inf")

# ---------------------------------------------------------------------------
# As comparações, escritas antes de qualquer cálculo.
#
# medida:   "razão" (A ÷ B) ou "diferença" (A − B).
# previsao: o intervalo aberto em que a hipótese, como escrita na exploração, põe a medida.
# minimo:   a menor diferença que mudaria a decisão, na mesma unidade da medida.
# ---------------------------------------------------------------------------
COMPARACOES = [
    {
        "hipotese": "H1",
        "comparacao": "per capita mediano, Pequeno ÷ Médio",
        "estatistica": "per_capita", "a": "Pequeno", "b": "Médio",
        "medida": "razão", "previsao": (1.0, 2.0),
        # A pergunta do trabalho é se os pequenos pagam "muito mais" por habitante.
        # Pagar o dobro ou mais justificaria priorizar os pequenos na fiscalização
        # do gasto per capita; abaixo do dobro, o porte sozinho não justifica.
        "minimo": 2.0,
    },
    {
        "hipotese": "H2",
        "comparacao": "contratos por 10 mil hab. (mediana), Pequeno ÷ Médio",
        "estatistica": "contratos_10mil", "a": "Pequeno", "b": "Médio",
        "medida": "razão", "previsao": (1.0, INFINITO),
        # O dobro de contratos por habitante indica compra fragmentada, e justificaria
        # recomendar compras conjuntas (consórcios, atas de registro de preço) aos pequenos.
        "minimo": 2.0,
    },
    {
        "hipotese": "H2",
        "comparacao": "contratos por 10 mil hab. (mediana), Pequeno ÷ Grande",
        "estatistica": "contratos_10mil", "a": "Pequeno", "b": "Grande",
        "medida": "razão", "previsao": (1.0, INFINITO),
        "minimo": 2.0,  # mesmo motivo da linha anterior
    },
    {
        "hipotese": "H2",
        "comparacao": "valor mediano do contrato (R$), Pequeno − Médio",
        "estatistica": "valor_contrato", "a": "Pequeno", "b": "Médio",
        "medida": "diferença", "previsao": (-INFINITO, 0.0),
        # Se o contrato típico dos pequenos custasse R$ 1.000 a mais, a explicação do
        # per capita passaria a ser preço, e a decisão seria auditar preço unitário.
        "minimo": 1000.0,
    },
    {
        "hipotese": "H2",
        "comparacao": "valor mediano do contrato (R$), Pequeno − Grande",
        "estatistica": "valor_contrato", "a": "Pequeno", "b": "Grande",
        "medida": "diferença", "previsao": (-INFINITO, 0.0),
        "minimo": 1000.0,  # mesmo motivo da linha anterior
    },
    {
        "hipotese": "H3",
        "comparacao": "fatia de Compras no valor (p.p.), Pequeno − Médio",
        "estatistica": "fatia_compras", "a": "Pequeno", "b": "Médio",
        "medida": "diferença", "previsao": (0.0, INFINITO),
        # Dez pontos percentuais a mais de Compras justificariam voltar aos pequenos
        # o apoio com referência de preço de medicamentos e insumos.
        "minimo": 10.0,
    },
    {
        "hipotese": "H3",
        "comparacao": "fatia de Compras no valor (p.p.), Médio − Grande",
        "estatistica": "fatia_compras", "a": "Médio", "b": "Grande",
        "medida": "diferença", "previsao": (0.0, INFINITO),
        "minimo": 10.0,  # mesmo motivo da linha anterior
    },
]


# Como cada estatística se calcula sobre as unidades de um grupo.
# Unidade é o município (H1, H2 contratos, H3) ou o contrato (H2 valor).
def mediana(x):
    return np.median(x)


def fatia(x):
    # x tem duas colunas por município: valor de Compras e valor total
    return 100 * x[:, 0].sum() / x[:, 1].sum()


ESTATISTICAS = {
    "per_capita": mediana,
    "contratos_10mil": mediana,
    "valor_contrato": mediana,
    "fatia_compras": fatia,
}


def carregar(con):
    con.execute(f"""
    CREATE VIEW contratos AS
    SELECT *, CASE WHEN dataPublicacao < DATE '{CORTE}' THEN 'explorada' ELSE 'guardada' END AS parte
    FROM '{TRUSTED}'
    WHERE dataPublicacao >= DATE '{INICIO}'
    """)

    # Um município por linha em cada parte, só os que publicaram contrato de saúde nela.
    # O per capita é razão das somas: total contratado ÷ população.
    municipios = con.sql("""
    SELECT parte, codigoIbge, porte_municipio AS porte,
           SUM(valorGlobal) / populacao_cidade AS per_capita,
           COUNT(*) * 10000.0 / populacao_cidade AS contratos_10mil,
           COALESCE(SUM(valorGlobal) FILTER (WHERE categoria = 'Compras'), 0) AS valor_compras,
           SUM(valorGlobal) AS valor_total
    FROM contratos
    GROUP BY parte, codigoIbge, porte_municipio, populacao_cidade
    ORDER BY parte, codigoIbge
    """).df()

    # O ORDER BY fixa a ordem das linhas; sem ele, a mesma semente sortearia outras.
    contratos = con.sql("""
    SELECT parte, porte_municipio AS porte, valorGlobal AS valor_contrato
    FROM contratos ORDER BY numeroControlePNCP
    """).df()
    return municipios, contratos


def unidades(municipios, contratos, parte, estatistica, porte):
    if estatistica == "valor_contrato":
        c = contratos[(contratos["parte"] == parte) & (contratos["porte"] == porte)]
        return c["valor_contrato"].to_numpy()
    m = municipios[(municipios["parte"] == parte) & (municipios["porte"] == porte)]
    if estatistica == "fatia_compras":
        return m[["valor_compras", "valor_total"]].to_numpy()
    return m[estatistica].to_numpy()


def comparar(a, b, estat, medida, rng):
    def calcular(x, y):
        ex, ey = estat(x), estat(y)
        return ex - ey if medida == "diferença" else ex / ey

    # Distância até "não há diferença": zero para a diferença, um para a razão
    def tamanho(v):
        return abs(v) if medida == "diferença" else abs(np.log(v))

    observada = calcular(a, b)

    # Bootstrap: sorteia cada grupo com reposição, do mesmo tamanho
    reamostradas = []
    for _ in range(RODADAS):
        xa = a[rng.integers(0, len(a), len(a))]
        xb = b[rng.integers(0, len(b), len(b))]
        reamostradas.append(calcular(xa, xb))
    ic_baixo, ic_alto = np.percentile(reamostradas, [2.5, 97.5])

    # Permutação: embaralha os rótulos de porte entre as unidades dos dois grupos
    juntos = np.concatenate([a, b])
    embaralhadas = []
    for _ in range(RODADAS):
        cartas = rng.permutation(juntos)
        embaralhadas.append(calcular(cartas[: len(a)], cartas[len(a):]))
    p_valor = np.mean([tamanho(v) >= tamanho(observada) for v in embaralhadas])

    return observada, ic_baixo, ic_alto, p_valor


def veredito(ic_baixo, ic_alto, previsao):
    # Faixa inteira dentro da previsão: confirmada. Inteira fora: não confirmada.
    # Uma parte dentro e outra fora: os dados não decidem.
    lo, hi = previsao
    if lo < ic_baixo and ic_alto < hi:
        return "confirmada"
    if ic_alto <= lo or ic_baixo >= hi:
        return "não confirmada"
    return "os dados não decidem"


def decisao(ic_baixo, ic_alto, minimo):
    # Tabela 4 da aula de Análise: a faixa diante do mínimo que mudaria a decisão
    if ic_baixo >= minimo:
        return "inteira acima do mínimo"
    if ic_alto < minimo:
        return "inteira abaixo do mínimo"
    return "os dados não decidem"


def veredito_da_hipotese(vereditos):
    if all(v == "confirmada" for v in vereditos):
        return "confirmada"
    if any(v == "não confirmada" for v in vereditos):
        return "não confirmada"
    return "os dados não decidem"


def br(x, casas=2):
    if x in (INFINITO, -INFINITO):
        return "∞" if x > 0 else "−∞"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def p_texto(p):
    return f"≤ {br(1 / RODADAS, 3)}" if p == 0 else br(p, 3)


def main():
    con = duckdb.connect()
    municipios, contratos = carregar(con)
    rng = np.random.default_rng(SEMENTE)  # semente fixa: a mesma saída a cada execução

    linhas = []
    for c in COMPARACOES:
        estat = ESTATISTICAS[c["estatistica"]]
        for parte in ["explorada", "guardada"]:
            a = unidades(municipios, contratos, parte, c["estatistica"], c["a"])
            b = unidades(municipios, contratos, parte, c["estatistica"], c["b"])
            observada, ic_baixo, ic_alto, p_valor = comparar(a, b, estat, c["medida"], rng)
            linhas.append({
                "hipotese": c["hipotese"], "comparacao": c["comparacao"], "parte": parte,
                "n_a": len(a), "n_b": len(b), "medida": c["medida"],
                "observada": observada, "ic_baixo": ic_baixo, "ic_alto": ic_alto,
                "p_valor": p_valor, "minimo": c["minimo"],
                "previsao_de": c["previsao"][0], "previsao_ate": c["previsao"][1],
                # Só a parte guardada recebe veredito
                "veredito": veredito(ic_baixo, ic_alto, c["previsao"]) if parte == "guardada" else "",
                "decisao": decisao(ic_baixo, ic_alto, c["minimo"]) if parte == "guardada" else "",
            })
    r = pd.DataFrame(linhas)

    print(f"Semente {SEMENTE}, {RODADAS} sorteios. Parte guardada: publicados a partir de {CORTE}.\n")
    for comparacao, g in r.groupby("comparacao", sort=False):
        exp, gua = g.iloc[0], g.iloc[1]
        print(f"{gua['hipotese']}  {comparacao}")
        print(f"    previsão: entre {br(gua['previsao_de'])} e {br(gua['previsao_ate'])}"
              f"   mínimo que mudaria a decisão: {br(gua['minimo'])}")
        for linha in (exp, gua):
            print(f"    {linha['parte']:<10} n = {linha['n_a']:>5} e {linha['n_b']:>5}   "
                  f"{br(linha['observada']):>10} ({br(linha['ic_baixo'])} a {br(linha['ic_alto'])})"
                  f"   p {p_texto(linha['p_valor'])}")
        print(f"    veredito: {gua['veredito']}; diante do mínimo: {gua['decisao']}\n")

    print("Veredito por hipótese (só a parte guardada):")
    guardada = r[r["parte"] == "guardada"]
    for hipotese, g in guardada.groupby("hipotese"):
        print(f"  {hipotese}: {veredito_da_hipotese(g['veredito'].tolist())}")

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(SAIDA, index=False)
    print(f"\ngravado em {SAIDA.relative_to(PROJECT_ROOT).as_posix()}")


if __name__ == "__main__":
    main()
