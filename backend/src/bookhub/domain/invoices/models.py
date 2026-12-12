from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import reduce
from uuid import uuid4

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Book
from bookhub.domain.pricing.discounts import AppliedDiscount
from bookhub.domain.shared.money import Money


def generate_invoice_number() -> str:
    return f"INV-{uuid4().hex[:8].upper()}"


@dataclass(frozen=True, slots=True)
class InvoiceLine:
    description: str
    amount: Money


@dataclass(frozen=True, slots=True)
class Invoice:
    customer_name: str
    customer_email: str
    lines: tuple[InvoiceLine, ...]
    discount: AppliedDiscount | None = None
    number: str = field(default_factory=generate_invoice_number)
    issued_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def issue(
        cls, customer: User, books: Iterable[Book], discount: AppliedDiscount | None
    ) -> Invoice:
        return cls(
            customer_name=customer.full_name,
            customer_email=customer.email,
            lines=tuple(InvoiceLine(book.title, book.price) for book in books),
            discount=discount,
        )

    @property
    def subtotal(self) -> Money:
        return reduce(lambda total, line: total + line.amount, self.lines, Money.zero())

    @property
    def discount_amount(self) -> Money:
        return self.discount.amount if self.discount else Money.zero()

    @property
    def total(self) -> Money:
        return self.subtotal - self.discount_amount
