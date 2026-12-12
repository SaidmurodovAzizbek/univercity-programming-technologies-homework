import smtplib
from email.message import EmailMessage

from bookhub.domain.notifications.models import Notification


class SmtpEmailNotifier:
    def __init__(self, host: str, port: int, sender: str) -> None:
        self._host = host
        self._port = port
        self._sender = sender

    def send(self, notification: Notification) -> None:
        message = EmailMessage()
        message["From"] = self._sender
        message["To"] = notification.recipient
        message["Subject"] = notification.subject
        message.set_content(notification.body)
        with smtplib.SMTP(self._host, self._port) as smtp:
            smtp.send_message(message)
