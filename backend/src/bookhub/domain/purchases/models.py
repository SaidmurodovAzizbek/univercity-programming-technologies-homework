from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from bookhub.domain.payments.receipts import PaymentReceipt
from bookhub.domain.shared.entity import Entity
from bookhub.domain.shared.money import Money


@dataclass(eq=False)
class Purchase(Entity):
    user_id: UUID
    book_id: UUID
    price: Money
    receipt: PaymentReceipt
    expires_at: datetime | None = None
    id: UUID = field(default_factory=uuid4)

    @property
    def purchased_at(self) -> datetime:
        return self.receipt.paid_at

    def is_active(self, at: datetime) -> bool:
        return self.expires_at is None or at < self.expires_at
