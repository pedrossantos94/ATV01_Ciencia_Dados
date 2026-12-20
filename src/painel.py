import json
from pathlib import Path

from catalogo import CATALOGO, conferir, consulta, formatar

# Calcula os números do painel com a consulta() do catálogo, escreve o título de cada gráfico
# ao lado do número que o sustenta e grava tudo em painel/visoes.js.
# A página painel/painel.html só desenha: não há fórmula de métrica aqui nem lá.

PROJECT_ROOT = Path(__file__).parent.parent
SAIDA = PROJECT_ROOT / "painel" / "visoes.js"

PORTES = ["Pequeno", "Médio", "Grande"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]

# Os cartões, na ordem de leitura: primeiro os KPIs, depois o que ajuda a lê-los.
# (métrica, rótulo, explicação, casas decimais). Nos KPIs, {p} e {m} são os valores do pequeno
# e do médio na métrica de PARTES, para o leitor ver de onde sai a razão.
CARTOES = [
    ("razao_per_capita", "Valor por habitante", "pequeno típico ({p}) ÷ médio ({m})", 1),
    ("razao_contratos_10mil", "Contratos por habitante",
     "pequeno típico ({p} por 10 mil) ÷ médio ({m})", 1),
    ("valor_mediano_contrato", "Contrato típico", "mediana, com empenhos e outros registros", 0),
    ("num_contratos", "Contratos de saúde", "publicados no mês", 0),
    ("municipios_com_contrato", "Municípios", "com contrato publicado no mês", 0),
]

PARTES = {"razao_per_capita": "per_capita_mediano", "razao_contratos_10mil": "contratos_10mil_mediano"}

# O relatório compara o valor do contrato só entre os formais, e o painel também
FORMAL = "instrumento = 'Contrato (termo inicial)'"

# O estado que a aba Estados mostra ao abrir. O leitor troca com um clique.
ESTADO_INICIAL = "MA"
NOMES_UF = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MG": "Minas Gerais",
    "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco",
    "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RO": "Rondônia",
    "RR": "Roraima", "RS": "Rio Grande do Sul", "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo",
    "TO": "Tocantins",
}

# Num estado, a mediana só se lê com pelo menos este número de municípios de cada porte, nos dois meses
MINIMO_MUNICIPIOS = 10


def nome_mes(mes):
    return MESES[mes.month - 1]


def por_grupo(metrica, dimensao, recorte="TRUE"):
    """{(mes, grupo): valor} de uma métrica do catálogo."""
    df = consulta(metrica, ["mes", dimensao], recorte)
    return {(linha.mes, getattr(linha, dimensao)): getattr(linha, metrica) for linha in df.itertuples()}


def barras(metrica, anterior, atual, casas, recorte="TRUE"):
    """Um gráfico de barras por porte, com o mês atual e o anterior."""
    v = por_grupo(metrica, "porte", recorte)
    return [{
        "grupo": p,
        "atual": v[atual, p], "atual_texto": formatar(v[atual, p], metrica, casas),
        "anterior": v[anterior, p], "anterior_texto": formatar(v[anterior, p], metrica, casas),
    } for p in PORTES]


# --- Títulos: modelos que a métrica preenche, com a troca de sinal prevista ---
def titulo_per_capita(razao):
    if razao < 1:
        return "O município pequeno típico contratou menos por habitante que o médio"
    return (f"O município pequeno típico contratou {formatar(razao, 'razao_per_capita', 1)} "
            "o valor por habitante do médio")


def titulo_por_habitante(razao):
    if razao < 1:
        return "Por habitante, o pequeno típico fez menos contratos que o médio"
    return f"Por habitante, o pequeno típico fez {formatar(razao, 'razao_contratos_10mil', 1)} os contratos do médio"


def titulo_quantidade(contratos_pequeno, contratos_medio, gente_pequeno, gente_medio):
    contratos = [formatar(x, "contratos_municipio_mediano", 0) for x in (contratos_pequeno, contratos_medio)]
    gente = [formatar(x / 1000, "populacao_mediana") for x in (gente_pequeno, gente_medio)]
    return (f"O pequeno típico fez {contratos[0]} contratos para {gente[0]} mil habitantes; "
            f"o médio, {contratos[1]} para {gente[1]} mil")


def titulo_valor(pequeno, medio):
    comparacao = "menos" if pequeno < medio else "mais"
    return (f"O contrato formal típico do pequeno vale {comparacao}: "
            f"{formatar(pequeno, 'valor_mediano_contrato', 0)}, contra "
            f"{formatar(medio, 'valor_mediano_contrato', 0)} no médio")


def titulo_estados(acima, total, anterior, atual):
    return (f"Em {acima} de {total} estados com dado suficiente, o pequeno superou o médio "
            f"em {nome_mes(anterior)} e em {nome_mes(atual)}")


def visao_geral(serie, anterior, atual):
    def explicar(m, explicacao):
        if m not in PARTES:
            return explicacao
        v = por_grupo(PARTES[m], "porte")
        return explicacao.format(p=formatar(v[atual, "Pequeno"], PARTES[m]), m=formatar(v[atual, "Médio"], PARTES[m]))

    cartoes = [{
        "metrica": m, "rotulo": rotulo, "explicacao": explicar(m, explicacao), "kpi": CATALOGO["metricas"][m]["kpi"],
        "valor": formatar(serie.loc[atual, m], m, casas),
        "variacao": formatar(serie.loc[atual, f"{m}_mom"], f"{m}_mom"),
    } for m, rotulo, explicacao, casas in CARTOES]
    return {
        "cartoes": cartoes,
        # Um gráfico por KPI, na ordem dos cartões
        "graficos": [{
            "titulo": titulo_per_capita(serie.loc[atual, "razao_per_capita"]),
            "subtitulo": "Valor contratado em saúde por habitante no município típico (mediana), em R$",
            "barras": barras("per_capita_mediano", anterior, atual, 2),
        }, {
            "titulo": titulo_por_habitante(serie.loc[atual, "razao_contratos_10mil"]),
            "subtitulo": "Contratos de saúde por 10 mil habitantes no município típico (mediana)",
            "barras": barras("contratos_10mil_mediano", anterior, atual, 2),
        }],
    }


def origem(serie, anterior, atual):
    valor = por_grupo("valor_mediano_contrato", "porte", FORMAL)
    contratos = por_grupo("contratos_municipio_mediano", "porte")
    gente = por_grupo("populacao_mediana", "porte")

    # O detalhe por porte, com a variação no mês. Proporção varia em p.p., as outras em %.
    tabela = []
    for m, casas, recorte, complemento in [
            ("per_capita_mediano", 2, "TRUE", ""), ("contratos_10mil_mediano", 2, "TRUE", ""),
            ("contratos_municipio_mediano", 0, "TRUE", ""), ("populacao_mediana", 0, "TRUE", ""),
            ("valor_mediano_contrato", 0, FORMAL, ", só formais"),
            ("valor_mediano_contrato", 0, "TRUE", ", com empenhos e outros"),
            ("fatia_compras", 1, "TRUE", ""), ("num_contratos", 0, "TRUE", ""),
            ("municipios_com_contrato", 0, "TRUE", "")]:
        v, mom = por_grupo(m, "porte", recorte), por_grupo(f"{m}_mom", "porte", recorte)
        tabela.append({"metrica": CATALOGO["metricas"][m]["nome"] + complemento, "portes": [
            {"valor": formatar(v[atual, p], m, casas), "variacao": formatar(mom[atual, p], f"{m}_mom")}
            for p in PORTES]})

    return {
        "quantidade": {
            "titulo": titulo_quantidade(contratos[atual, "Pequeno"], contratos[atual, "Médio"],
                                        gente[atual, "Pequeno"], gente[atual, "Médio"]),
            "subtitulo": f"Município típico (mediana) em {nome_mes(atual)}. Cada quadrado é um contrato; "
                         "cada ponto, mil habitantes",
            # Gráfico de unidades: quantos quadrados e quantos pontos desenhar. O grande fica na
            # tabela, porque centenas de pontos não se leem de relance.
            "unidades": [{
                "grupo": p,
                "contratos": round(contratos[atual, p]), "milhares": round(gente[atual, p] / 1000),
                "contratos_texto": formatar(contratos[atual, p], "contratos_municipio_mediano", 0),
                "habitantes_texto": formatar(gente[atual, p], "populacao_mediana"),
            } for p in ["Pequeno", "Médio"]],
        },
        "valor": {
            "titulo": titulo_valor(valor[atual, "Pequeno"], valor[atual, "Médio"]),
            "subtitulo": "Valor do contrato típico (mediana), em R$, sem empenhos e outros registros",
            "barras": barras("valor_mediano_contrato", anterior, atual, 0, FORMAL),
        },
        "portes": PORTES,
        "tabela": tabela,
    }


def estados(anterior, atual):
    razao = por_grupo("razao_per_capita", "uf")
    valor, municipios = {}, {}
    for porte in ["Pequeno", "Médio"]:
        valor[porte] = por_grupo("per_capita_mediano", "uf", f"porte = '{porte}'")
        municipios[porte] = por_grupo("municipios_com_contrato", "uf", f"porte = '{porte}'")

    def razao_texto(x):
        # Só o número, porque a coluna já diz que é razão. Sem médio ou sem pequeno, não existe.
        return formatar(x, "razao_per_capita").split(" ")[0]

    linhas = []
    for uf in sorted({uf for _, uf in razao}):
        n = {(mes, p): municipios[p].get((mes, uf), 0) for mes in (anterior, atual) for p in municipios}
        suficiente = min(n.values()) >= MINIMO_MUNICIPIOS
        r_atual, r_anterior = razao.get((atual, uf)), razao.get((anterior, uf))
        linhas.append({
            "uf": uf, "nome": NOMES_UF[uf], "suficiente": suficiente,
            "n_pequeno": n[atual, "Pequeno"], "n_medio": n[atual, "Médio"],
            "pequeno": formatar(valor["Pequeno"].get((atual, uf)), "per_capita_mediano"),
            "medio": formatar(valor["Médio"].get((atual, uf)), "per_capita_mediano"),
            # O número só vai à página para os estados que entram no gráfico
            "atual": r_atual if suficiente else None, "atual_texto": razao_texto(r_atual),
            "anterior": r_anterior if suficiente else None, "anterior_texto": razao_texto(r_anterior),
        })

    no_grafico = sorted((x for x in linhas if x["suficiente"]), key=lambda x: -x["atual"])
    acima = sum(x["atual"] > 1 and x["anterior"] > 1 for x in no_grafico)
    return {
        "titulo": titulo_estados(acima, len(no_grafico), anterior, atual),
        "subtitulo": "Valor por habitante do pequeno típico ÷ o do médio típico. "
                     "À esquerda da linha de 1, o pequeno contratou menos.",
        "minimo_municipios": MINIMO_MUNICIPIOS,
        "inicial": ESTADO_INICIAL,
        "barras": [{"grupo": x["uf"], **{k: x[k] for k in ("atual", "atual_texto", "anterior", "anterior_texto")}}
                   for x in no_grafico],
        "tabela": linhas,
    }


def main():
    serie = conferir()  # para com erro se alguma métrica não bater com a gold
    anterior, atual = serie.index[-2], serie.index[-1]

    visoes = {
        "mes_atual": nome_mes(atual), "mes_anterior": nome_mes(anterior), "ano": atual.year,
        "visao_geral": visao_geral(serie, anterior, atual),
        "origem": origem(serie, anterior, atual),
        "estados": estados(anterior, atual),
    }

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    # allow_nan=False: um NaN quebraria a página sem avisar
    texto = json.dumps(visoes, ensure_ascii=False, indent=1, allow_nan=False)
    SAIDA.write_text(f"// Gerado por src/painel.py. Não edite à mão.\nwindow.VISOES = {texto};\n",
                     encoding="utf-8", newline="\n")

    print(f"Visão geral, {nome_mes(atual)} de {atual.year} contra {nome_mes(anterior)}:")
    for c in visoes["visao_geral"]["cartoes"]:
        print(f"  {c['rotulo']:<28}{c['valor']:>12}{c['variacao']:>10}{'   KPI' if c['kpi'] else ''}")
    print("\nTítulos:")
    for t in [*visoes["visao_geral"]["graficos"], visoes["origem"]["quantidade"],
              visoes["origem"]["valor"], visoes["estados"]]:
        print(f"  {t['titulo']}")
    print(f"\ngravado em {SAIDA.relative_to(PROJECT_ROOT).as_posix()}; abra painel/painel.html no navegador")


if __name__ == "__main__":
    main()
