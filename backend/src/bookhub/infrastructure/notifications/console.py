import sys
from typing import TextIO

from bookhub.domain.notifications.models import Notification


class ConsoleNotifier:
    def __init__(self, stream: TextIO = sys.stdout) -> None:
        self._stream = stream

    def send(self, notification: Notification) -> None:
        self._stream.write(f"To: {notification.recipient}\nSubject: {notification.subject}\n\n")
        self._stream.write(f"{notification.body}\n")
