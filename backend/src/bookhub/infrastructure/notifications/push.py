import logging
from dataclasses import dataclass

from bookhub.domain.notifications.models import Notification

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class PushMessage:
    app_id: str
    device_token: str
    title: str
    body: str


class PushNotifier:
    def __init__(self, app_id: str) -> None:
        self._app_id = app_id
        self.sent: list[PushMessage] = []

    def send(self, notification: Notification) -> None:
        message = PushMessage(
            app_id=self._app_id,
            device_token=notification.recipient,
            title=notification.subject,
            body=notification.body,
        )
        self.sent.append(message)
        logger.info("Push to %s: %s", message.device_token, message.title)
