from pathlib import Path

import duckdb
import pandas as pd

# Catálogo de métricas: o único lugar do projeto em que uma métrica tem fórmula.
# O painel e o relatório importam a consulta() daqui e não escrevem cálculo próprio.
# Lê só a gold. Rodar este arquivo confere cada métrica e imprime o catálogo.
#
# Objetivo da gestão: dar escala à compra de saúde dos municípios pequenos. Os dois KPIs
# acompanham esse objetivo: a distância entre pequenos e médios no valor e na quantidade de
# contratos por habitante. As outras métricas respondem a perguntas de diagnóstico.

PROJECT_ROOT = Path(__file__).parent.parent
DIR_GOLD = (PROJECT_ROOT / "data" / "gold").as_posix()

CATALOGO = {
    "fatos": {
        # Uma linha por contrato publicado no PNCP
        "contratos": {
            "granularidade": "um contrato",
            "dimensoes": ["mes", "porte", "uf", "categoria", "instrumento"],
        },
        # Uma linha por município em cada mês, só os que publicaram contrato de saúde nele.
        # A categoria não chega aqui: ela é do contrato, e um município tem várias.
        "municipios": {
            "granularidade": "um município em um mês",
            "dimensoes": ["mes", "porte", "uf"],
        },
        # A mesma granularidade, contando só o instrumento "Contrato (termo inicial)".
        # Empenhos e "outros" são a maior parte dos registros, e de valor baixo.
        "municipios_formais": {
            "granularidade": "um município em um mês",
            "dimensoes": ["mes", "porte", "uf"],
        },
    },
    "metricas": {
        # --- KPIs ---
        "razao_per_capita": {
            "nome": "Per capita: pequeno ÷ médio", "kpi": True, "fato": "municipios",
            "formula": "MEDIAN(valor_global / populacao) FILTER (WHERE porte = 'Pequeno')"
                       " / MEDIAN(valor_global / populacao) FILTER (WHERE porte = 'Médio')",
            "filtro": "porte IN ('Pequeno', 'Médio')",
            "compara": "porte", "unidade": "vezes",
            "pergunta": "Os pequenos contratam muito mais por habitante que os médios?",
        },
        "razao_contratos_10mil": {
            "nome": "Contratos por habitante: pequeno ÷ médio", "kpi": True, "fato": "municipios",
            "formula": "MEDIAN(contratos * 10000.0 / populacao) FILTER (WHERE porte = 'Pequeno')"
                       " / MEDIAN(contratos * 10000.0 / populacao) FILTER (WHERE porte = 'Médio')",
            "filtro": "porte IN ('Pequeno', 'Médio')",
            "compara": "porte", "unidade": "vezes",
            "pergunta": "Os pequenos dividem cada contrato por muito menos gente que os médios?",
        },
        # --- Métricas de diagnóstico ---
        "razao_per_capita_formal": {
            "nome": "Per capita só de contratos formais: pequeno ÷ médio", "kpi": False,
            "fato": "municipios_formais",
            "formula": "MEDIAN(valor_global / populacao) FILTER (WHERE porte = 'Pequeno')"
                       " / MEDIAN(valor_global / populacao) FILTER (WHERE porte = 'Médio')",
            "filtro": "porte IN ('Pequeno', 'Médio')",
            "compara": "porte", "unidade": "vezes",
            "pergunta": "A diferença continua sem empenhos e outros registros?",
        },
        "per_capita_mediano": {
            "nome": "Valor por habitante no município típico", "kpi": False, "fato": "municipios",
            "formula": "MEDIAN(valor_global / populacao)", "unidade": "R$",
            "pergunta": "Quanto o município típico de cada porte contrata por habitante?",
        },
        "contratos_10mil_mediano": {
            "nome": "Contratos por 10 mil habitantes no município típico", "kpi": False, "fato": "municipios",
            "formula": "MEDIAN(contratos * 10000.0 / populacao)", "unidade": "contratos",
            "pergunta": "Quantos contratos o município típico faz para o seu tamanho?",
        },
        "contratos_municipio_mediano": {
            "nome": "Contratos no município típico", "kpi": False, "fato": "municipios",
            "formula": "MEDIAN(contratos)", "unidade": "contratos",
            "pergunta": "O pequeno faz mais contratos que o médio?",
        },
        "populacao_mediana": {
            "nome": "População do município típico", "kpi": False, "fato": "municipios",
            "formula": "MEDIAN(populacao)", "unidade": "habitantes", "casas": 0,
            "pergunta": "Por quanta gente cada contrato se divide?",
        },
        "municipios_com_contrato": {
            "nome": "Municípios com contrato de saúde", "kpi": False, "fato": "municipios",
            "formula": "COUNT(DISTINCT municipio_sk)", "unidade": "municípios",
            "pergunta": "Quantos municípios o número representa?",
        },
        "valor_mediano_contrato": {
            "nome": "Valor do contrato típico", "kpi": False, "fato": "contratos",
            "formula": "MEDIAN(valor_global)", "unidade": "R$",
            "pergunta": "O contrato dos pequenos é mais caro?",
        },
        "num_contratos": {
            "nome": "Contratos de saúde", "kpi": False, "fato": "contratos",
            "formula": "COUNT(*)", "unidade": "contratos",
            "pergunta": "Quantos contratos foram publicados?",
        },
        "fatia_compras": {
            "nome": "Fatia de Compras no valor", "kpi": False, "fato": "contratos",
            "formula": "SUM(valor_global) FILTER (WHERE categoria = 'Compras') / SUM(valor_global)",
            "compara": "categoria", "unidade": "%",
            "pergunta": "O que se contrata muda com o porte?",
        },
        # Total em reais: poucos contratos muito altos e suspeitos pesam nele.
        # Fica para conferência e contexto, e não vai para os cartões do painel.
        "valor_total": {
            "nome": "Valor contratado", "kpi": False, "fato": "contratos",
            "formula": "SUM(valor_global)", "unidade": "R$",
            "pergunta": "Quanto foi contratado ao todo?",
        },
    },
}

# Métricas derivadas: a base contra ela mesma no mês anterior (MoM). O dado cobre só julho e
# agosto/2026, então não há ano anterior. Proporção varia em p.p.; as outras, em %.
for _chave, _m in list(CATALOGO["metricas"].items()):
    CATALOGO["metricas"][f"{_chave}_mom"] = {
        "nome": f"{_m['nome']}, contra o mês anterior", "kpi": False,
        "base": _chave, "deslocamento_meses": 1,
        "comparacao": "p.p." if _m["unidade"] == "%" else "%",
    }


def _conectar():
    if not Path(DIR_GOLD, "fato_contratos.parquet").exists():
        raise SystemExit("A gold não existe. Rode antes: uv run python src/model.py")
    con = duckdb.connect()

    # Uma view por fato, com as dimensões ao lado. Toda junção é de muitos para um.
    # mes é o primeiro dia do mês de publicação, e não da assinatura.
    con.execute(f"""
    CREATE VIEW contratos AS
    SELECT f.numeroControlePNCP, date_trunc('month', f.data_publicacao)::DATE AS mes,
           f.municipio_sk, m.populacao, m.porte, m.uf, k.categoria, f.instrumento, f.valor_global
    FROM '{DIR_GOLD}/fato_contratos.parquet' f
    JOIN '{DIR_GOLD}/dim_municipio.parquet' m USING (municipio_sk)
    JOIN '{DIR_GOLD}/dim_categoria.parquet' k USING (categoria_sk)
    """)
    con.execute(f"""
    CREATE VIEW municipios AS
    SELECT f.municipio_sk, f.mes, m.porte, m.uf, m.populacao, f.contratos, f.valor_global
    FROM '{DIR_GOLD}/fato_municipio.parquet' f
    JOIN '{DIR_GOLD}/dim_municipio.parquet' m USING (municipio_sk)
    """)
    con.execute("""
    CREATE VIEW municipios_formais AS
    SELECT c.municipio_sk, c.mes, c.porte, c.uf, c.populacao,
           COUNT(*) AS contratos, SUM(c.valor_global) AS valor_global
    FROM contratos c WHERE c.instrumento = 'Contrato (termo inicial)' GROUP BY ALL
    """)
    return con


con = _conectar()


def _subconsulta(metrica, agrupamento, recorte):
    """SQL de uma métrica: uma linha por grupo."""
    if metrica not in CATALOGO["metricas"]:
        raise ValueError(f"{metrica} não está no catálogo")
    m = CATALOGO["metricas"][metrica]

    if "base" in m:
        # O período vai no agrupamento. No recorte, o mês anterior sairia antes da comparação.
        if "mes" not in agrupamento:
            raise ValueError(f"{metrica} precisa de 'mes' no agrupamento")
        if "mes" in recorte:
            raise ValueError(f"{metrica}: peça todos os meses e escolha a linha no resultado, "
                             "em vez de recortar por mes")
        base = _subconsulta(m["base"], agrupamento, recorte)
        conta = (f"a.{m['base']} - b.{m['base']}" if m["comparacao"] == "p.p."
                 else f"a.{m['base']} / b.{m['base']} - 1")
        colunas = ", ".join(f"a.{d}" for d in agrupamento)
        juncao = " AND ".join(
            [f"a.mes = b.mes + INTERVAL {m['deslocamento_meses']} MONTH"]
            + [f"a.{d} = b.{d}" for d in agrupamento if d != "mes"])
        return f"(SELECT {colunas}, {conta} AS {metrica} FROM {base} a LEFT JOIN {base} b ON {juncao})"

    dimensoes = [d for d in CATALOGO["fatos"][m["fato"]]["dimensoes"] if d != m.get("compara")]
    fora = [d for d in agrupamento if d not in dimensoes]
    if fora:
        raise ValueError(f"{metrica} não se agrupa por {fora}; pode ser por {dimensoes}")
    colunas = ", ".join([*agrupamento, f"{m['formula']} AS {metrica}"])
    return (f"(SELECT {colunas} FROM {m['fato']} "
            f"WHERE ({m.get('filtro', 'TRUE')}) AND ({recorte}) GROUP BY ALL)")


def consulta(metricas, agrupamento=(), recorte="TRUE"):
    """Calcula métricas do catálogo. Com agrupamento ou mais de uma métrica, devolve um
    DataFrame; com uma só e sem agrupamento, devolve o número.

    Proporções saem de 0 a 1, e variações em % também (0,05 é +5%).
    Sem 'mes' no agrupamento nem no recorte, as métricas da fato municipios olham cada
    município uma vez por mês, e o resultado continua na escala de um mês."""
    if isinstance(metricas, str):
        metricas = [metricas]
    partes = [_subconsulta(m, list(agrupamento), recorte) for m in metricas]
    juncao = " NATURAL JOIN " if agrupamento else " CROSS JOIN "
    resultado = con.sql("SELECT * FROM " + juncao.join(partes) + " ORDER BY ALL").df()
    if agrupamento or len(metricas) > 1:
        return resultado
    return resultado[metricas[0]].item()


# ---------------------------------------------------------------------------
# Conferência: cada métrica contra um número calculado por outro caminho, em pandas,
# direto das tabelas da gold, sem as views e sem as fórmulas do catálogo.
# O model.py já bateu a fato_contratos com a camada anterior no centavo.
# ---------------------------------------------------------------------------
def _valores_de_referencia():
    fato = pd.read_parquet(f"{DIR_GOLD}/fato_contratos.parquet")
    municipio = pd.read_parquet(f"{DIR_GOLD}/dim_municipio.parquet").set_index("municipio_sk")
    categoria = pd.read_parquet(f"{DIR_GOLD}/dim_categoria.parquet").set_index("categoria_sk")["categoria"]
    fato["mes"] = pd.to_datetime(fato["data_publicacao"]).dt.to_period("M").dt.to_timestamp()

    referencia = {}
    for mes, f in fato.groupby("mes"):
        # Refaz a agregada a partir dos contratos, para conferir também a fato_municipio
        por_municipio = f.groupby("municipio_sk")["valor_global"].agg(["size", "sum"])
        populacao = municipio["populacao"].reindex(por_municipio.index)
        porte = municipio["porte"].reindex(por_municipio.index)
        per_capita = por_municipio["sum"] / populacao
        por_10mil = por_municipio["size"] / populacao * 10000
        pequeno, medio = porte == "Pequeno", porte == "Médio"
        formais = f[f["instrumento"] == "Contrato (termo inicial)"].groupby("municipio_sk")["valor_global"].sum()
        formal = formais / municipio["populacao"].reindex(formais.index)
        porte_formal = municipio["porte"].reindex(formais.index)
        compras = f["categoria_sk"].map(categoria) == "Compras"
        referencia[mes] = {
            "razao_per_capita": per_capita[pequeno].median() / per_capita[medio].median(),
            "razao_contratos_10mil": por_10mil[pequeno].median() / por_10mil[medio].median(),
            "razao_per_capita_formal": (formal[porte_formal == "Pequeno"].median()
                                        / formal[porte_formal == "Médio"].median()),
            "per_capita_mediano": per_capita.median(),
            "contratos_10mil_mediano": por_10mil.median(),
            "contratos_municipio_mediano": por_municipio["size"].median(),
            "populacao_mediana": populacao.median(),
            "municipios_com_contrato": len(por_municipio),
            "valor_mediano_contrato": f["valor_global"].median(),
            "num_contratos": len(f),
            "fatia_compras": f.loc[compras, "valor_global"].sum() / f["valor_global"].sum(),
            "valor_total": f["valor_global"].sum(),
        }

    meses = sorted(referencia)
    for anterior, atual in zip(meses, meses[1:]):
        for chave, m in CATALOGO["metricas"].items():
            if "base" in m:
                a, b = referencia[atual][m["base"]], referencia[anterior][m["base"]]
                referencia[atual][chave] = a - b if m["comparacao"] == "p.p." else a / b - 1
    return referencia


def conferir():
    """Para com erro se alguma métrica não bater com a referência ou ficar sem conferência."""
    referencia = _valores_de_referencia()
    obtido = consulta(list(CATALOGO["metricas"]), ["mes"]).set_index("mes")
    erros, conferidas = [], set()
    for mes, valores in referencia.items():
        for chave, esperado in valores.items():
            conferidas.add(chave)
            valor = obtido.loc[mes, chave]
            if not abs(valor - esperado) <= 1e-9 * max(1.0, abs(esperado)):
                erros.append(f"{chave} em {mes:%m/%Y}: catálogo {valor}, referência {esperado}")
    erros += [f"{chave}: sem conferência" for chave in CATALOGO["metricas"] if chave not in conferidas]
    if erros:
        raise SystemExit("PAROU: o catálogo não bate com a gold\n  " + "\n  ".join(erros))
    return obtido


def formatar(valor, metrica, casas=None):
    """Escreve o valor de uma métrica como o leitor o vê, com a unidade do catálogo.
    casas troca o número de casas decimais, para quem lê de relance."""
    m = CATALOGO["metricas"][metrica]
    if pd.isna(valor):
        return "–"

    def br(x, padrao):
        n = padrao if casas is None else casas
        return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")

    if "base" in m:
        sinal = "+" if valor > 0 else ""
        return f"{sinal}{br(100 * valor, 1)}{' p.p.' if m['comparacao'] == 'p.p.' else '%'}"
    if m["unidade"] == "R$":
        return f"R$ {br(valor, 2)}"
    if m["unidade"] == "%":
        return f"{br(100 * valor, 1)}%"
    if m["unidade"] == "vezes":
        return f"{br(valor, 2)} {'vezes' if abs(valor) >= 2 else 'vez'}"
    return br(valor, m.get("casas", 2 if m["formula"].startswith("MEDIAN") else 0))


def main():
    obtido = conferir()

    print("Fatos:")
    for nome, fato in CATALOGO["fatos"].items():
        print(f"  {nome:<20}{fato['granularidade']:<26}dimensões: {', '.join(fato['dimensoes'])}")

    bases = {k: m for k, m in CATALOGO["metricas"].items() if "base" not in m}
    print(f"\nMétricas (todas conferidas contra a gold):\n  {'':<29}{'KPI':<5}{'fato':<20}"
          + "".join(f"{f'{mes:%m/%Y}':>22}" for mes in obtido.index) + f"{'variação':>12}")
    for chave, m in bases.items():
        valores = "".join(f"{formatar(v, chave):>22}" for v in obtido[chave])
        variacao = formatar(obtido[f"{chave}_mom"].iloc[-1], f"{chave}_mom")
        print(f"  {chave:<29}{'sim' if m['kpi'] else 'não':<5}{m['fato']:<20}{valores}{variacao:>12}")


if __name__ == "__main__":
    main()
