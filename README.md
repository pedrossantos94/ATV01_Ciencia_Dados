# Análise de Contratações em Saúde - Brasil

Investigação pautada na metodologia OSEMN para responder à seguinte pergunta analítica: 
**"Entre municípios de mesmo porte populacional, os municípios pequenos pagam um valor per capita muito mais alto em itens de saúde?"**

**Fontes:**
- Contratos de Saúde: PNCP (Portal Nacional de Contratações Públicas) - Acesso API.
- População: SIDRA IBGE (Censo 2022, tabela 4709) - Acesso API.

### Como reproduzir o projeto:
Nenhuma API key é necessária (os dois portais são abertos sem autenticação). O `.env.example` existe só para manter a sequência abaixo.

```bash
git clone https://github.com/pedrossantos94/ATV01_Ciencia_Dados
cd ATV01_Ciencia_Dados
cp .env.example .env
uv sync
uv run python src/ingest.py
uv run quarto render analises/diagnostico.qmd
uv run python src/transform.py
uv run quarto render analises/exploracao.qmd
uv run python src/model.py
uv run python src/analise.py
uv run python src/catalogo.py
uv run python src/painel.py
uv run quarto render entregas/etapa-3/relatorio.qmd
```

O Quarto vem instalado pelo `uv sync` (pacote `quarto-cli`), então não é preciso instalá-lo à parte. Os PDFs são gerados com Typst, que já vem com o Quarto, então não é preciso instalar LaTeX.

`data/raw/` não vai para o repositório, então o `ingest.py` baixa tudo de novo. Ele coleta todos os contratos publicados no PNCP em **julho e agosto de 2026** (cerca de 355 mil contratos, uns 615 MB), um arquivo por dia em `data/raw/pncp/`. Isso leva cerca de uma hora, porque o script espaça os pedidos para respeitar o limite da API. Agosto é o mês da exploração e da análise; julho serve só de mês anterior, para o painel comparar. Cada dia é conferido contra o total informado pela API e só ganha checkpoint (`data/raw/.meta/`) se estiver completo. Se a coleta cair ou algum dia ficar incompleto, basta rodar o `ingest.py` de novo: ele pula os dias já completos. Os órgãos corrigem e retiram contratos depois de publicados, então uma recoleta pode trazer números um pouco diferentes dos do relatório.

### Camadas de dados
- `data/raw/`: JSON bruto das duas APIs (`ingest.py`); o PNCP fica em `data/raw/pncp/`, um arquivo por dia.
- `data/trusted/contratos_saude.parquet`: contratos de saúde de órgãos municipais, validados pelo contrato Pandera (`transform.py`).
- `data/quarentena/rejeitados.parquet`: contratos que falharam no contrato, com o motivo (`transform.py`): valor zero ou negativo, ou acima de R$ 50 mil por habitante num só contrato, tratado como erro de digitação.
- `data/gold/`: modelo estrela (`model.py`).

O `analise.py` lê a trusted e confere as hipóteses da exploração na parte guardada (contratos publicados de 25 a 31/08/2026). Ele imprime a diferença, o intervalo de 95%, o p-valor e o veredito de cada comparação, e grava tudo em `analises/saidas/hipoteses.csv`. A semente é fixa, então os números se repetem.

### Tabelas em `data/gold/`
| Tabela | Uma linha por |
|:--|:--|
| `fato_contratos` | contrato de saúde publicado no PNCP |
| `fato_municipio` | município e mês de publicação (fato agregada: contratos e valor total) |
| `dim_data` | dia, do primeiro ao último contrato |
| `dim_municipio` | município (código IBGE, UF, população, porte) |
| `dim_fornecedor` | fornecedor (CNPJ/CPF) |
| `dim_categoria` | categoria do processo no PNCP |

### Catálogo de métricas
O `src/catalogo.py` é o único lugar em que uma métrica tem fórmula; o painel e o relatório importam a função `consulta()` dele. Rodar o arquivo confere cada métrica contra um cálculo independente feito direto na gold, para com erro se algo não bater, e imprime os valores de cada mês.

| Métrica | KPI | Fato | Unidade |
|:--|:--|:--|:--|
| `razao_per_capita` | sim | municípios | vezes (pequeno ÷ médio) |
| `razao_contratos_10mil` | sim | municípios | vezes (pequeno ÷ médio) |
| `razao_per_capita_formal` | não | municípios, só contratos formais | vezes (pequeno ÷ médio) |
| `per_capita_mediano` | não | municípios | R$ por habitante no mês |
| `contratos_10mil_mediano` | não | municípios | contratos por 10 mil habitantes no mês |
| `contratos_municipio_mediano` | não | municípios | contratos no mês |
| `populacao_mediana` | não | municípios | habitantes |
| `municipios_com_contrato` | não | municípios | municípios |
| `valor_mediano_contrato` | não | contratos | R$ |
| `num_contratos` | não | contratos | contratos |
| `fatia_compras` | não | contratos | % do valor |
| `valor_total` | não | contratos | R$ |

A fato `contratos` tem uma linha por contrato, e a `municipios`, uma por município em cada mês. A `municipios_formais` tem a mesma granularidade, mas conta só o instrumento "Contrato (termo inicial)", sem empenhos e outros registros. Cada métrica tem uma derivada com o sufixo `_mom`, que a compara com o mês anterior, em p.p. para proporção e em % para as outras. Não há comparação com o ano anterior, porque o dado cobre só julho e agosto de 2026.

### Painel
Para abrir, dê dois cliques em `painel/painel.html`; não precisa de servidor nem de internet. O `src/painel.py` calcula os números com a `consulta()` do catálogo, escreve os títulos e grava tudo em `painel/visoes.js`. A página só desenha. São três abas:

- **Visão geral:** cinco métricas comparadas com o mês anterior; cada KPI vem com o gráfico por porte que o explica.
- **De onde vem a diferença:** quantos contratos o município típico faz, para quanta gente, e quanto vale o contrato formal. A tabela traz todas as métricas por porte.
- **Estados:** pequenos contra médios em cada estado; um clique abre a ficha do estado, e a inicial se troca em `ESTADO_INICIAL`, no `painel.py`. Só entram no gráfico os que têm ao menos 10 municípios de cada porte nos dois meses.

### Entregas
Os relatórios e os slides ficam em `entregas/`, uma pasta por etapa, com a fonte `.qmd` e o PDF entregue:

| Pasta | Conteúdo |
|:--|:--|
| `entregas/etapa-2/` | relatório da Etapa 2 (da trusted ao gold) e as duas saídas do `model.py` citadas nele, em `saidas/` |
| `entregas/etapa-3/` | relatório da Etapa 3 e os slides da apresentação de encerramento |

O `relatorio.pdf` da Etapa 2 é o arquivo que foi entregue. Renderizar `entregas/etapa-2/relatorio.qmd` gera uma versão nova e sobrescreve esse PDF.

### Relatório
`entregas/etapa-3/relatorio.qmd` gera `entregas/etapa-3/relatorio.pdf`, escrito para a coordenação de apoio aos municípios de uma Secretaria Estadual de Saúde. Os números vêm do catálogo e do `hipoteses.csv`, e a renderização para, com `AssertionError`, se um título deixar de bater com o dado; isso pode acontecer depois de uma recoleta, e nesse caso o título precisa ser reescrito. As matrículas ficam fora do repositório: para que saiam no PDF, crie `analises/integrantes.txt` com uma linha por integrante, `Nome (matrícula)`. Sem o arquivo, saem só os nomes.

### Apresentação
`uv run quarto render entregas/etapa-3/apresentacao.qmd` gera os slides em `entregas/etapa-3/apresentacao.pdf`, com os números do catálogo. Não faz parte da sequência acima. A imagem do painel (`analises/saidas/painel_estados.png`) é uma captura de tela; refaça-a se o painel mudar.
