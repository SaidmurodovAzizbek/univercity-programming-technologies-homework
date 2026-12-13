from decimal import Decimal

import pytest

from bookhub.domain.shared.errors import CurrencyMismatchError, InvalidMoneyError
from bookhub.domain.shared.money import Money


def test_amount_is_rounded_to_two_decimal_places() -> None:
    assert Money.of("10.005").amount == Decimal("10.01")


def test_negative_amount_is_rejected() -> None:
    with pytest.raises(InvalidMoneyError):
        Money.of(-1)


def test_addition_and_subtraction() -> None:
    assert Money.of(100) + Money.of(50) == Money.of(150)
    assert Money.of(100) - Money.of(40) == Money.of(60)


def test_subtraction_below_zero_is_rejected() -> None:
    with pytest.raises(InvalidMoneyError):
        Money.of(10) - Money.of(20)


def test_multiplication_by_factor() -> None:
    assert Money.of(25) * 3 == Money.of(75)


def test_different_currencies_cannot_be_combined() -> None:
    with pytest.raises(CurrencyMismatchError):
        Money.of(10, "UZS") + Money.of(10, "USD")


def test_comparison_and_zero_check() -> None:
    assert Money.of(5) < Money.of(10)
    assert Money.of(10) <= Money.of(10)
    assert Money.zero().is_zero


def test_string_representation_is_human_readable() -> None:
    assert str(Money.of(1_500_000)) == "1,500,000.00 UZS"
