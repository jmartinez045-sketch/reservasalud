"""Adaptador SMTP para enviar las notificaciones de citas."""

import os
import smtplib
from email.message import EmailMessage


class NotificadorSMTP:
    def __init__(self, host: str | None = None, port: int | None = None) -> None:
        self.host = host or os.environ.get("SMTP_HOST", "localhost")
        self.port = port or int(os.environ.get("SMTP_PORT", "11025"))

    def enviar(self, destinatario: str, asunto: str, cuerpo: str) -> None:
        mensaje = EmailMessage()
        mensaje["From"] = "avisos@reservasalud.test"
        mensaje["To"] = destinatario
        mensaje["Subject"] = asunto
        mensaje.set_content(cuerpo)
        with smtplib.SMTP(self.host, self.port, timeout=10) as smtp:
            smtp.send_message(mensaje)
