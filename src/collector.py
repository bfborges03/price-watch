import json
import re
from datetime import datetime
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from bs4 import BeautifulSoup

URL_PAGINA = 'https://pagbank.com.br/para-seu-negocio/maquininhas'
HEADERS = {"User-Agent": "Mozilla/5.0 (projeto-estudo price-watch)"}

TABELAS = {
    "promocional": "Promocional",
    "ate-2000": "Até R$ 2.000",
    "acima-2000": "Acima de R$ 2.000",
}

def achar_js(url_pagina):
    """Descobre qual script da página contém as tabelas de taxas."""
    html = requests.get(url_pagina, headers=HEADERS, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all("script", src=True):
        url_script = urljoin(url_pagina, tag["src"])
        resposta = requests.get(url_script, headers=HEADERS, timeout=30)
        if "Elo e demais bandeiras" in resposta.text:
            return resposta.text
    raise RuntimeError("Script com as tabelas não encontrado")


def decodificar(texto):
    """Converte escapes JavaScript (\\xe9) em caracteres normais."""
    return re.sub(
        r"\\x([0-9a-fA-F]{2})",
        lambda m: chr(int(m.group(1), 16)),
        texto,
    )


def extrair_tabela(js, chave):
    padrao = (
        r'"?' + re.escape(chave) + r'"?\s*:\s*\{\s*'
        r'headers\s*:\s*(\[.*?\])\s*,\s*rows\s*:\s*(\[\[.*?\]\])\s*\}'
    )
    achado = re.search(padrao, js, re.DOTALL)
    if not achado:
        raise ValueError(f"Tabela '{chave}' não encontrada")
    cabecalho = json.loads(decodificar(achado.group(1)))
    linhas = json.loads(decodificar(achado.group(2)))
    return cabecalho, linhas


def para_numero(texto):
    return float(texto.replace("%", "").replace(",", "."))


def coletar():
    """Coleta as três tabelas e devolve um DataFrame em formato longo."""
    js = achar_js(URL_PAGINA)
    coletado_em = datetime.now(ZoneInfo("America/Sao_Paulo")).isoformat(timespec="seconds")

    registros = []
    for chave, descricao in TABELAS.items():
        cabecalho, linhas = extrair_tabela(js, chave)
        for linha in linhas:
            metodo = linha[0]
            for bandeira, valor in zip(cabecalho[1:], linha[1:]):
                registros.append({
                    "tabela": chave,
                    "descricao": descricao,
                    "metodo_pagamento": metodo,
                    "grupo_bandeira": bandeira,
                    "taxa_percentual": para_numero(valor),
                    "collected_at": coletado_em,
                    "source_url": URL_PAGINA,
                })
    return pd.DataFrame(registros)


if __name__ == "__main__":
    df = coletar()
    print(df.shape)
    print(df.groupby("tabela").size())
    print(df.head(10))