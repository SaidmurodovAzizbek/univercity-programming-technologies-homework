from collections.abc import Callable

from bookhub.core.config import Settings
from bookhub.domain.notifications.models import NotificationChannel
from bookhub.domain.notifications.notifier import Notifier
from bookhub.domain.shared.errors import DomainError
from bookhub.infrastructure.notifications.push import PushNotifier
from bookhub.infrastructure.notifications.sms import SmsNotifier
from bookhub.infrastructure.notifications.smtp import SmtpEmailNotifier

NotifierCreator = Callable[[], Notifier]


class UnsupportedChannelError(DomainError):
    def __init__(self, channel: str) -> None:
        super().__init__(f"Notification channel '{channel}' is not supported")
        self.channel = channel


class NotificationFactory:
    def __init__(self) -> None:
        self._creators: dict[str, NotifierCreator] = {}

    @property
    def channels(self) -> tuple[str, ...]:
        return tuple(self._creators)

    def register(self, channel: str, creator: NotifierCreator) -> None:
        self._creators[channel] = creator

    def create(self, channel: str) -> Notifier:
        creator = self._creators.get(channel)
        if creator is None:
            raise UnsupportedChannelError(channel)
        return creator()


def build_notification_factory(settings: Settings) -> NotificationFactory:
    factory = NotificationFactory()
    factory.register(
        NotificationChannel.EMAIL,
        lambda: SmtpEmailNotifier(settings.smtp_host, settings.smtp_port, settings.mail_sender),
    )
    factory.register(NotificationChannel.SMS, lambda: SmsNotifier(settings.sms_sender))
    factory.register(NotificationChannel.PUSH, lambda: PushNotifier(settings.push_app_id))
    return factory
