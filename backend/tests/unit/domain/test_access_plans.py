from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.payments.receipts import PaymentMethodType, PaymentReceipt
from bookhub.domain.pricing.access import (
    SEVEN_DAY_RENTAL,
    THIRTY_DAY_RENTAL,
    AccessPricer,
    InvalidAccessPlanError,
    PermanentAccess,
    RentalAccess,
)
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.money import Money

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=UTC)
BOOK = Book(title="Nido", price=Money.of(20_000), authors=[Author("Erkin Vohidov")])


@pytest.mark.parametrize(
    ("plan", "expected_price", "expected_expiry"),
    [
        (PermanentAccess(), Money.of(20_000), None),
        (SEVEN_DAY_RENTAL, Money.of(6_000), NOW + timedelta(days=7)),
        (THIRTY_DAY_RENTAL, Money.of(10_000), NOW + timedelta(days=30)),
    ],
    ids=["permanent", "7-days", "30-days"],
)
def test_each_plan_prices_and_expires_differently(
    plan: PermanentAccess | RentalAccess,
    expected_price: Money,
    expected_expiry: datetime | None,
) -> None:
    assert plan.price_for(BOOK.price) == expected_price
    assert plan.expires_at(NOW) == expected_expiry


def test_pricer_strategy_can_be_changed_at_runtime() -> None:
    pricer = AccessPricer(PermanentAccess())
    permanent_quote = pricer.quote(BOOK, NOW)

    pricer.change_plan(SEVEN_DAY_RENTAL)
    rental_quote = pricer.quote(BOOK, NOW)

    assert permanent_quote.price == Money.of(20_000)
    assert rental_quote.price == Money.of(6_000)
    assert rental_quote.plan_name == "7-day rental"
    assert pricer.plan is SEVEN_DAY_RENTAL


@pytest.mark.parametrize(("days", "rate"), [(0, "0.5"), (7, "0"), (7, "1.2")])
def test_invalid_rental_is_rejected(days: int, rate: str) -> None:
    with pytest.raises(InvalidAccessPlanError):
        RentalAccess(days, Decimal(rate))


def test_purchase_is_active_until_expiry() -> None:
    receipt = PaymentReceipt(PaymentMethodType.WALLET, Money.of(6_000), "WALLET", paid_at=NOW)
    rental = Purchase(
        user_id=BOOK.id,
        book_id=BOOK.id,
        price=Money.of(6_000),
        receipt=receipt,
        expires_at=NOW + timedelta(days=7),
    )

    assert rental.is_active(NOW + timedelta(days=6))
    assert not rental.is_active(NOW + timedelta(days=7))
