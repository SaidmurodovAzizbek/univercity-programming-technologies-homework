import logging

from cryptography.fernet import Fernet

from bookhub.core.config import get_settings
from bookhub.domain.notifications.models import Notification, NotificationChannel
from bookhub.infrastructure.notifications.console import ConsoleNotifier
from bookhub.infrastructure.notifications.decorators import EncryptingNotifier, LoggingNotifier
from bookhub.infrastructure.notifications.factory import build_notification_factory


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    factory = build_notification_factory(get_settings())
    factory.register("console", ConsoleNotifier)
    print(f"Kanallar: {', '.join(factory.channels)}")

    receipt = Notification("+998901234567", "BookHub chek", "Nido kitobi uchun 20,000.00 UZS")
    LoggingNotifier(factory.create(NotificationChannel.SMS)).send(receipt)
    LoggingNotifier(factory.create(NotificationChannel.PUSH)).send(receipt)

    key = Fernet.generate_key()
    secure_console = LoggingNotifier(EncryptingNotifier(factory.create("console"), key))
    secure_console.send(receipt)


if __name__ == "__main__":
    main()
