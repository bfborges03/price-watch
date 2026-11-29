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
            "price-watch: sem mudanças essa semana",
            "Olá! Aqui está a atualização semanal: nenhuma taxa mudou "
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
    usuario = os.environ["EMAIL_USER"].strip()
    senha = os.environ["EMAIL_PASSWORD"].replace(" ", "").strip()
    destinos = [d.strip() for d in os.environ["EMAIL_TO"].split(",")]
    servidor = os.environ.get("SMTP_HOST", "smtp.gmail.com")

    print(f"Diagnóstico: usuário com {len(usuario)} caracteres, "
          f"senha com {len(senha)} caracteres, {len(destinos)} destinatário(s)")

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = usuario
    msg["To"] = ", ".join(destinos)
    msg.set_content(corpo)

    ultimo_erro = None
    for porta in (465, 587):
        try:
            if porta == 465:
                smtp = smtplib.SMTP_SSL(servidor, porta, timeout=30)
            else:
                smtp = smtplib.SMTP(servidor, porta, timeout=30)
                smtp.starttls()
            with smtp:
                smtp.login(usuario, senha)
                smtp.send_message(msg)
            print(f"E-mail enviado pela porta {porta}.")
            return
        except (smtplib.SMTPException, OSError) as erro:
            print(f"Falha na porta {porta}: {erro!r}")
            ultimo_erro = erro
    raise ultimo_erro
