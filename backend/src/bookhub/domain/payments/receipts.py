from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from bookhub.domain.shared.money import Money


class PaymentMethodType(StrEnum):
    CARD = "card"
    WALLET = "wallet"
    GIFT_CARD = "gift_card"


@dataclass(frozen=True, slots=True)
class PaymentReceipt:
    method: PaymentMethodType
    amount: Money
    reference: str
    paid_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    transaction_id: UUID = field(default_factory=uuid4)
