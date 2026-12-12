import logging

from bookhub.domain.notifications.models import Notification

logger = logging.getLogger(__name__)


class SmsNotifier:
    MAX_LENGTH = 160

    def __init__(self, sender_name: str) -> None:
        self._sender_name = sender_name
        self.sent: list[str] = []

    def send(self, notification: Notification) -> None:
        text = self._compose(notification)
        self.sent.append(text)
        logger.info("SMS from %s to %s: %s", self._sender_name, notification.recipient, text)

    def _compose(self, notification: Notification) -> str:
        text = f"{notification.subject}: {notification.body}"
        if len(text) <= self.MAX_LENGTH:
            return text
        return text[: self.MAX_LENGTH - 3] + "..."
