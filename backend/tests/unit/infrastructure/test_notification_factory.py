import pytest

from bookhub.core.config import Settings
from bookhub.domain.notifications.models import Notification, NotificationChannel
from bookhub.infrastructure.notifications.factory import (
    NotificationFactory,
    UnsupportedChannelError,
    build_notification_factory,
)
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier
from bookhub.infrastructure.notifications.push import PushNotifier
from bookhub.infrastructure.notifications.sms import SmsNotifier
from bookhub.infrastructure.notifications.smtp import SmtpEmailNotifier


@pytest.fixture
def factory() -> NotificationFactory:
    return build_notification_factory(Settings(_env_file=None))


@pytest.mark.parametrize(
    ("channel", "expected_type"),
    [
        (NotificationChannel.EMAIL, SmtpEmailNotifier),
        (NotificationChannel.SMS, SmsNotifier),
        (NotificationChannel.PUSH, PushNotifier),
    ],
)
def test_factory_creates_notifier_for_channel(
    factory: NotificationFactory, channel: NotificationChannel, expected_type: type
) -> None:
    assert isinstance(factory.create(channel), expected_type)


def test_unknown_channel_is_rejected(factory: NotificationFactory) -> None:
    with pytest.raises(UnsupportedChannelError):
        factory.create("fax")


def test_new_channel_is_registered_without_changing_factory(factory: NotificationFactory) -> None:
    telegram = InMemoryNotifier()

    factory.register("telegram", lambda: telegram)

    assert factory.create("telegram") is telegram
    assert "telegram" in factory.channels


def test_sms_is_truncated_to_single_message() -> None:
    sms = SmsNotifier("BookHub")

    sms.send(Notification("+998901234567", "Chek", "x" * 300))

    assert len(sms.sent[0]) == SmsNotifier.MAX_LENGTH
    assert sms.sent[0].endswith("...")


def test_push_notifier_builds_push_message() -> None:
    push = PushNotifier("bookhub")

    push.send(Notification("device-token", "Kitob sotib olindi", "Nido"))

    [message] = push.sent
    assert message.app_id == "bookhub"
    assert message.title == "Kitob sotib olindi"
