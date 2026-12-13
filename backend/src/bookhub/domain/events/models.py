from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from bookhub.domain.invoices.models import Invoice
from bookhub.domain.shared.money import Money


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, kw_only=True)
class BookPurchased(DomainEvent):
    user_id: UUID
    book_id: UUID
    book_title: str
    price: Money


@dataclass(frozen=True, kw_only=True)
class CheckoutCompleted(DomainEvent):
    user_id: UUID
    customer_email: str
    invoice: Invoice
