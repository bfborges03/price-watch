import os

from src.collector import coletar
from src.notifier import enviar_email, montar_email
from src.storage import carregar_ultima_coleta, comparar, salvar

def main():
    atual = coletar()
    anterior = carregar_ultima_coleta()
    mudancas = comparar(anterior, atual)
    salvar(atual)

    assunto, corpo = montar_email(mudancas, anterior is None)
    print(assunto)
    print(corpo)

    if os.environ.get("EMAIL_USER"):
        enviar_email(assunto, corpo)
        print("E-mail enviado.")
    else:
        print("EMAIL_USER não configurado: e-mail não enviado.")


if __name__ == "__main__":
    main()