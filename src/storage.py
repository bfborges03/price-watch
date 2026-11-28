from pathlib import Path
import pandas as pd

ARQUIVO_HISTORICO = Path("data/price_historico.csv")
CHAVE = ["tabela", "metodo_pagamento", "grupo_bandeira"]

def carregar_ultima_coleta():
    """Devolve a coleta mais recente do histórico, ou None se não existir."""
    if not ARQUIVO_HISTORICO.exists():
        return None
    historico = pd.read_csv(ARQUIVO_HISTORICO)
    ultima = historico["collected_at"].max()
    return historico[historico["collected_at"] == ultima]

def  comparar(anterior, atual):
    """Devolve só as taxas que mudaram, apareceram ou sumiram."""
    if anterior is None:
        return pd.DataFrame()
    cols = CHAVE + ["taxa_percentual"]
    junto = anterior[cols].merge(
        atual[cols], on=CHAVE, how="outer", suffixes=("_antes", "_agora")
    )
    mudou = junto["taxa_percentual_antes"] != junto["taxa_percentual_agora"]
    return junto[mudou]


def salvar(atual):
    """Acrescenta a coleta de agora no final do histórico."""
    ARQUIVO_HISTORICO.parent.mkdir(parents=True, exist_ok=True)
    atual.to_csv(
        ARQUIVO_HISTORICO,
        mode="a",
        header=not ARQUIVO_HISTORICO.exists(),
        index=False,
    )