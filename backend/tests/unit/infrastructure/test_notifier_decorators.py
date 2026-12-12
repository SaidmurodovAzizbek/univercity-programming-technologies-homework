import logging

import pytest
from cryptography.fernet import Fernet

from bookhub.domain.notifications.models import Notification
from bookhub.infrastructure.notifications.decorators import EncryptingNotifier, LoggingNotifier
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier

RECEIPT = Notification("reader@bookhub.uz", "BookHub chek", "Jami: 30,000.00 UZS")


class FailingNotifier:
    def send(self, notification: Notification) -> None:
        raise ConnectionError("SMTP server is unavailable")


def test_logging_notifier_delegates_and_logs(caplog: pytest.LogCaptureFixture) -> None:
    inner = InMemoryNotifier()

    with caplog.at_level(logging.INFO):
        LoggingNotifier(inner).send(RECEIPT)

    assert inner.sent == [RECEIPT]
    assert "Sending 'BookHub chek'" in caplog.text
    assert "Sent 'BookHub chek'" in caplog.text


def test_logging_notifier_logs_and_reraises_failures(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO), pytest.raises(ConnectionError):
        LoggingNotifier(FailingNotifier()).send(RECEIPT)

    assert "Failed to send 'BookHub chek'" in caplog.text


def test_encrypting_notifier_hides_body_from_transport() -> None:
    key = Fernet.generate_key()
    inner = InMemoryNotifier()

    EncryptingNotifier(inner, key).send(RECEIPT)

    [sent] = inner.sent
    assert sent.recipient == RECEIPT.recipient
    assert sent.body != RECEIPT.body
    assert Fernet(key).decrypt(sent.body.encode()).decode() == RECEIPT.body


def test_decorators_can_be_stacked() -> None:
    key = Fernet.generate_key()
    inner = InMemoryNotifier()
    notifier = LoggingNotifier(EncryptingNotifier(inner, key))

    notifier.send(RECEIPT)

    assert Fernet(key).decrypt(inner.sent[0].body.encode()).decode() == RECEIPT.body
