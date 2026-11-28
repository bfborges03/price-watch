from src.collector import coletar
from src.storage import carregar_ultima_coleta, comparar, salvar

def main():
    atual = coletar()
    anterior = carregar_ultima_coleta()
    mudancas = comparar(anterior, atual)
    salvar(atual)

    if anterior is None:
        print("Primeira coleta: histórico criado")
    elif mudancas.empty:
        print("Sem mudanças desde a ultima coleta")
    else:
        print(f"{len(mudancas)} taxas mudaram:")
        print(mudancas.to_string(index=False))
if __name__ == "__main__":
    main()