import logging

from cryptography.fernet import Fernet

from bookhub.domain.notifications.models import Notification
from bookhub.domain.notifications.notifier import Notifier

logger = logging.getLogger(__name__)


class NotifierDecorator:
    def __init__(self, inner: Notifier) -> None:
        self._inner = inner

    def send(self, notification: Notification) -> None:
        self._inner.send(notification)


class LoggingNotifier(NotifierDecorator):
    def __init__(self, inner: Notifier, log: logging.Logger = logger) -> None:
        super().__init__(inner)
        self._log = log

    def send(self, notification: Notification) -> None:
        self._log.info("Sending '%s' to %s", notification.subject, notification.recipient)
        try:
            super().send(notification)
        except Exception:
            self._log.exception("Failed to send '%s'", notification.subject)
            raise
        self._log.info("Sent '%s' to %s", notification.subject, notification.recipient)


class EncryptingNotifier(NotifierDecorator):
    def __init__(self, inner: Notifier, key: bytes) -> None:
        super().__init__(inner)
        self._cipher = Fernet(key)

    def send(self, notification: Notification) -> None:
        encrypted_body = self._cipher.encrypt(notification.body.encode()).decode()
        super().send(
            Notification(
                recipient=notification.recipient,
                subject=notification.subject,
                body=encrypted_body,
            )
        )
