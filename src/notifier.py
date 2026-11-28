import os
import smtplib
from email.message import EmailMessage


def montar_email(mudancas, primeira_coleta):
    """Escolhe o assunto e o texto conforme o que aconteceu."""
    if primeira_coleta:
        return (
            "price-watch: primeira coleta",
            "Olá! O monitoramento começou e o histórico foi criado. "
            "A partir da próxima coleta, os avisos mostrarão o que mudou.",
        )
    if mudancas.empty:
        return (
            "price-watch: sem mudanças hoje",
            "Olá! Aqui está a atualização: nenhuma taxa mudou "
            "desde a última coleta.",
        )
    corpo = (
        "Olá! Aqui está a atualização: "
        f"{len(mudancas)} taxa(s) mudaram.\n\n"
        + mudancas.to_string(index=False)
    )
    return "price-watch: taxas alteradas", corpo



def enviar_email(assunto, corpo):
    """Envia o e-mail usando as configurações das variáveis de ambiente."""
    usuario = os.environ["EMAIL_USER"]
    senha = os.environ["EMAIL_PASSWORD"]
    destinos = [d.strip() for d in os.environ["EMAIL_TO"].split(",")]
    servidor = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    porta = int(os.environ.get("SMTP_PORT", "465"))

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = usuario
    msg["To"] = ", ".join(destinos)
    msg.set_content(corpo)

    with smtplib.SMTP_SSL(servidor, porta) as smtp:
        smtp.login(usuario, senha)
        smtp.send_message(msg)