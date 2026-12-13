import logging
from uuid import uuid4

import pytest

from bookhub.domain.events.models import BookPurchased, CheckoutCompleted
from bookhub.domain.invoices.models import Invoice, InvoiceLine
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier
from bookhub.services.subscribers.audit_trail import AuditTrail
from bookhub.services.subscribers.invoice_email import InvoiceEmailSubscriber
from bookhub.services.subscribers.sales_statistics import SalesStatistics


def test_sales_statistics_counts_copies_and_revenue() -> None:
    statistics = SalesStatistics()
    nido, devor = uuid4(), uuid4()

    for book_id, title, price in [(nido, "Nido", 10), (nido, "Nido", 10), (devor, "Devor", 25)]:
        statistics(
            BookPurchased(user_id=uuid4(), book_id=book_id, book_title=title, price=Money.of(price))
        )

    assert statistics.copies_sold(nido) == 2
    assert statistics.total_revenue == Money.of(45)
    assert statistics.bestsellers(1) == [("Nido", 2)]


def test_invoice_email_subscriber_sends_rendered_invoice() -> None:
    notifier = InMemoryNotifier()
    invoice = Invoice(
        customer_name="Ali",
        customer_email="ali@bookhub.uz",
        lines=(InvoiceLine("Nido", Money.of(10)),),
    )

    InvoiceEmailSubscriber(PlainTextInvoiceRenderer(), notifier)(
        CheckoutCompleted(user_id=uuid4(), customer_email="ali@bookhub.uz", invoice=invoice)
    )

    [notification] = notifier.sent
    assert notification.recipient == "ali@bookhub.uz"
    assert invoice.number in notification.body


def test_audit_trail_records_event_names(caplog: pytest.LogCaptureFixture) -> None:
    audit = AuditTrail()

    with caplog.at_level(logging.INFO):
        audit(BookPurchased(user_id=uuid4(), book_id=uuid4(), book_title="X", price=Money.of(1)))

    assert [record.event_name for record in audit.records] == ["BookPurchased"]
    assert "Audit: BookPurchased" in caplog.text
