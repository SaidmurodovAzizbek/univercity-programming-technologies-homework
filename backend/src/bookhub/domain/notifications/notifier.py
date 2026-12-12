from typing import Protocol

from bookhub.domain.notifications.models import Notification


class Notifier(Protocol):
    def send(self, notification: Notification) -> None: ...
