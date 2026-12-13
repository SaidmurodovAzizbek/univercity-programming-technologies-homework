from decimal import Decimal

import pytest

from bookhub.domain.pricing.discounts import (
    AppliedDiscount,
    BulkPurchaseDiscount,
    DiscountCalculator,
    DiscountContext,
    DiscountPolicy,
    FirstPurchaseDiscount,
    InvalidDiscountError,
    PromoCodeDiscount,
)
from bookhub.domain.shared.money import Money


def make_context(
    item_count: int = 1, previous_purchase_count: int = 1, promo_code: str | None = None
) -> DiscountContext:
    return DiscountContext(
        subtotal=Money.of(100_000),
        item_count=item_count,
        previous_purchase_count=previous_purchase_count,
        promo_code=promo_code,
    )


def test_promo_code_is_case_insensitive() -> None:
    policy = PromoCodeDiscount("bookhub10", Decimal("0.10"))

    assert policy.is_applicable(make_context(promo_code="BookHub10"))
    assert not policy.is_applicable(make_context(promo_code="OTHER"))
    assert policy.apply(make_context()) == AppliedDiscount("Promo code BOOKHUB10", Money.of(10_000))


def test_bulk_discount_requires_minimum_items() -> None:
    policy = BulkPurchaseDiscount(min_items=3)

    assert not policy.is_applicable(make_context(item_count=2))
    assert policy.is_applicable(make_context(item_count=3))
    assert policy.calculate(make_context()) == Money.of(15_000)


def test_first_purchase_discount_applies_only_to_new_customers() -> None:
    policy = FirstPurchaseDiscount()

    assert policy.is_applicable(make_context(previous_purchase_count=0))
    assert not policy.is_applicable(make_context(previous_purchase_count=2))


@pytest.mark.parametrize("rate", [Decimal(0), Decimal(1), Decimal("-0.1")])
def test_rate_must_be_between_zero_and_one(rate: Decimal) -> None:
    with pytest.raises(InvalidDiscountError):
        FirstPurchaseDiscount(rate)


def test_calculator_uses_first_applicable_policy() -> None:
    calculator = DiscountCalculator([BulkPurchaseDiscount(), FirstPurchaseDiscount()])

    discount = calculator.calculate(make_context(item_count=3, previous_purchase_count=0))

    assert discount is not None
    assert discount.name == "Bulk purchase"


def test_calculator_returns_none_when_nothing_applies() -> None:
    assert DiscountCalculator([BulkPurchaseDiscount()]).calculate(make_context()) is None


def test_new_policy_is_added_without_changing_calculator() -> None:
    class WeekendDiscount(DiscountPolicy):
        @property
        def name(self) -> str:
            return "Weekend"

        def is_applicable(self, context: DiscountContext) -> bool:
            return True

        def calculate(self, context: DiscountContext) -> Money:
            return Money.of(1_000)

    discount = DiscountCalculator([WeekendDiscount()]).calculate(make_context())

    assert discount == AppliedDiscount("Weekend", Money.of(1_000))
