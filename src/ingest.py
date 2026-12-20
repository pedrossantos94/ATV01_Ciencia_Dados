import hashlib
import json
import time
import urllib.request
import urllib.error
from datetime import date, datetime, timedelta
from pathlib import Path

# 1. Configuração de Diretórios
PROJECT_ROOT = Path(__file__).parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PNCP_DIR = RAW_DIR / "pncp"
META_DIR = RAW_DIR / ".meta"

# Período coletado do PNCP: julho e agosto/2026 inteiros, pela data de publicação.
# Agosto é o mês analisado; julho entrou na Etapa 3 como mês anterior, para o painel comparar.
PNCP_INICIO = date(2026, 7, 1)
PNCP_FIM = date(2026, 8, 31)
TAMANHO_PAGINA = 500  # maior página que a API aceita
PAUSA_PAGINA = 3       # segundos entre páginas; com 1s a API passou a responder 429

def criar_diretorios():
    """Garante que as pastas de dados brutos existam antes de salvar qualquer coisa."""
    PNCP_DIR.mkdir(parents=True, exist_ok=True)
    META_DIR.mkdir(parents=True, exist_ok=True)

# === Módulo de Idempotência ===
def _carregar_checkpoint(nome_base):
    """Verifica se a fonte de dados já foi baixada com sucesso (via .meta)."""
    checkpoint_path = META_DIR / f".checkpoint_{nome_base}.json"
    if checkpoint_path.exists():
        with open(checkpoint_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def _salvar_checkpoint(nome_base, caminho_arquivo, qtd_registros):
    """Salva um recibo (checkpoint) com Hash provando que o download já foi feito."""
    checkpoint_path = META_DIR / f".checkpoint_{nome_base}.json"
    sha256 = hashlib.sha256()
    sha256.update(caminho_arquivo.read_bytes())

    dados = {
        "fonte": nome_base,
        "arquivo": str(caminho_arquivo),
        "hash_sha256": sha256.hexdigest(),
        "total_registros": qtd_registros,
        "coletado_em": datetime.now().isoformat()
    }

    with open(checkpoint_path, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=2)

# === Módulo de Coleta ===
def baixar_json(url, max_retries=7):
    """Baixa uma URL e devolve o JSON. Tenta de novo com espera crescente se falhar.
    No 429 (pedidos demais), espera o que a API pedir no Retry-After, ou ao menos um minuto."""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    retry_delay = 5
    for tentativa in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                if response.status == 204:  # o PNCP responde 204 quando não há registros
                    return {}
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                pedido = e.headers.get("Retry-After", "")
                retry_delay = max(retry_delay, 60, int(pedido) if pedido.isdigit() else 0)
            elif e.code < 500:
                raise  # erro do pedido (ex.: 400): tentar de novo não resolve
            print(f"  erro {e.code}, nova tentativa em {retry_delay}s")
        except Exception as e:
            print(f"  erro {e}, nova tentativa em {retry_delay}s")
        time.sleep(retry_delay)
        retry_delay *= 2
    raise RuntimeError(f"Falhou {max_retries} vezes: {url}")

def coletar_ibge():
    """Consome a API do IBGE para obter a população de todos os municípios."""
    return baixar_json("https://apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/all")

def coletar_pncp_dia(dia):
    """Baixa todos os contratos publicados no PNCP num dia, página por página.
    Devolve os contratos e o total que a API diz existir, para conferir a completude."""
    contratos = []
    total_api = 0
    pagina = 1
    d = dia.strftime("%Y%m%d")

    while True:
        # Com www: em 19/12/2026 o certificado do PNCP passou a valer só para esse endereço
        url = (f"https://www.pncp.gov.br/api/consulta/v1/contratos?dataInicial={d}&dataFinal={d}"
               f"&pagina={pagina}&tamanhoPagina={TAMANHO_PAGINA}")
        dados = baixar_json(url)
        itens = dados.get('data', [])
        total_api = dados.get('totalRegistros', 0)
        contratos.extend(itens)

        if pagina >= dados.get('totalPaginas', 0):
            return contratos, total_api
        pagina += 1
        time.sleep(PAUSA_PAGINA)

def coletar_pncp():
    """Coleta o período dia a dia. Cada dia vira um arquivo e só ganha checkpoint
    se a quantidade baixada bater com o total informado pela API."""
    dia = PNCP_INICIO
    incompletos = []
    while dia <= PNCP_FIM:
        fonte = f"pncp_{dia.isoformat()}"
        if _carregar_checkpoint(fonte):
            print(f"[SKIP] {fonte}: já coletado.")
        else:
            contratos, total_api = coletar_pncp_dia(dia)
            caminho = PNCP_DIR / f"{dia.isoformat()}.json"
            with open(caminho, 'w', encoding='utf-8') as f:
                json.dump(contratos, f, ensure_ascii=False)

            if len(contratos) == total_api:
                _salvar_checkpoint(fonte, caminho, len(contratos))
                print(f"PNCP {dia}: {len(contratos)} contratos (completo)")
            else:
                incompletos.append(dia)
                print(f"PNCP {dia}: {len(contratos)} de {total_api} contratos (INCOMPLETO, sem checkpoint)")
        dia += timedelta(days=1)

    if incompletos:
        print(f"\nDias incompletos: {[d.isoformat() for d in incompletos]}. Rode o ingest.py de novo.")

def salvar_raw(dados, nome_base):
    if not dados:
        print(f"Nenhum dado para salvar em {nome_base}.")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho = RAW_DIR / f"{nome_base}_{timestamp}.json"

    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

    _salvar_checkpoint(nome_base, caminho, len(dados))
    return caminho

def main():
    print("=== Iniciando Pipeline de Ingestão (Obtain) ===\n")
    criar_diretorios()

    # --- Passo B: Coletar IBGE ---
    fonte_ibge = "ibge_populacao"
    if _carregar_checkpoint(fonte_ibge):
        print(f"[SKIP] Pulando {fonte_ibge}: Os dados já foram coletados anteriormente.")
    else:
        salvar_raw(coletar_ibge(), fonte_ibge)

    # --- Passo C: Coletar PNCP (um arquivo por dia em data/raw/pncp/) ---
    coletar_pncp()

if __name__ == "__main__":
    main()
