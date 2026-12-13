from bookhub.domain.events.models import CheckoutCompleted
from bookhub.domain.invoices.renderer import InvoiceRenderer
from bookhub.domain.notifications.models import Notification
from bookhub.domain.notifications.notifier import Notifier


class InvoiceEmailSubscriber:
    def __init__(self, renderer: InvoiceRenderer, notifier: Notifier) -> None:
        self._renderer = renderer
        self._notifier = notifier

    def __call__(self, event: CheckoutCompleted) -> None:
        self._notifier.send(
            Notification(
                recipient=event.customer_email,
                subject=f"BookHub invoice {event.invoice.number}",
                body=self._renderer.render(event.invoice),
            )
        )
