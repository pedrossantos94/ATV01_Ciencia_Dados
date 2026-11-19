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
```

O Quarto vem instalado pelo `uv sync` (pacote `quarto-cli`), então não é preciso instalá-lo à parte. Para gerar o PDF do diagnóstico é preciso uma instalação de LaTeX (`uv run quarto install tinytex`); para só o HTML, use `--to html`.

`data/raw/` não vai para o repositório, então o `ingest.py` baixa tudo de novo. Ele coleta todos os contratos publicados no PNCP em **agosto de 2026** (cerca de 180 mil contratos, uns 310 MB), um arquivo por dia em `data/raw/pncp/`. Isso leva de 30 a 40 minutos. Cada dia é conferido contra o total informado pela API e só ganha checkpoint (`data/raw/.meta/`) se estiver completo. Se a coleta cair ou algum dia ficar incompleto, basta rodar o `ingest.py` de novo: ele pula os dias já completos. Contratos publicados com atraso podem fazer uma recoleta trazer números um pouco diferentes dos do relatório.

### Camadas de dados
- `data/raw/`: JSON bruto das duas APIs (`ingest.py`); o PNCP fica em `data/raw/pncp/`, um arquivo por dia.
- `data/trusted/contratos_saude.parquet`: contratos de saúde de órgãos municipais, validados pelo contrato Pandera (`transform.py`).
- `data/quarentena/rejeitados.parquet`: contratos que falharam no contrato, com o motivo (`transform.py`).
- `data/gold/`: modelo estrela (`model.py`).

### Tabelas em `data/gold/`
| Tabela | Uma linha por |
|:--|:--|
| `fato_contratos` | contrato de saúde publicado no PNCP |
| `fato_municipio` | município (fato agregada: contratos e valor total) |
| `dim_data` | dia, do primeiro ao último contrato |
| `dim_municipio` | município (código IBGE, UF, população, porte) |
| `dim_fornecedor` | fornecedor (CNPJ/CPF) |
| `dim_categoria` | categoria do processo no PNCP |
