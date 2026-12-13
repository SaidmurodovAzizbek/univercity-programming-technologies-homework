from datetime import date

import pytest

from bookhub.domain.accounts.models import Wallet
from bookhub.domain.payments.errors import InvalidPaymentDetailsError, PaymentDeclinedError
from bookhub.domain.payments.methods import (
    CardPayment,
    GiftCardPayment,
    PaymentMethod,
    WalletPayment,
)
from bookhub.domain.payments.receipts import PaymentMethodType
from bookhub.domain.shared.money import Money

VALID_CARD_NUMBER = "4111 1111 1111 1111"
FUTURE_DATE = date(2099, 12, 31)
PAST_DATE = date(2000, 1, 31)


def build_payment_methods() -> list[PaymentMethod]:
    return [
        CardPayment(VALID_CARD_NUMBER, "Ali Valiyev", FUTURE_DATE),
        WalletPayment(Wallet(Money.of(100_000))),
        GiftCardPayment("BOOKHUB2026", Money.of(100_000)),
    ]


@pytest.mark.parametrize(
    ("payment_method", "expected_type"),
    list(
        zip(
            build_payment_methods(),
            [PaymentMethodType.CARD, PaymentMethodType.WALLET, PaymentMethodType.GIFT_CARD],
            strict=True,
        )
    ),
    ids=["card", "wallet", "gift-card"],
)
def test_every_payment_method_returns_receipt(
    payment_method: PaymentMethod, expected_type: PaymentMethodType
) -> None:
    receipt = payment_method.pay(Money.of(30_000))

    assert receipt.method is expected_type
    assert receipt.amount == Money.of(30_000)
    assert receipt.reference


def test_zero_amount_payment_is_rejected() -> None:
    with pytest.raises(InvalidPaymentDetailsError):
        WalletPayment(Wallet(Money.of(10))).pay(Money.zero())


def test_card_number_is_validated_and_masked() -> None:
    card = CardPayment(VALID_CARD_NUMBER, "ali valiyev", FUTURE_DATE)

    assert card.masked_number == "**** **** **** 1111"
    assert card.holder_name == "ALI VALIYEV"
    with pytest.raises(InvalidPaymentDetailsError):
        CardPayment("4111 1111 1111 1112", "Ali Valiyev", FUTURE_DATE)


def test_expired_card_is_declined() -> None:
    card = CardPayment(VALID_CARD_NUMBER, "Ali Valiyev", PAST_DATE)

    with pytest.raises(PaymentDeclinedError):
        card.pay(Money.of(1_000))


def test_wallet_payment_withdraws_from_wallet() -> None:
    wallet = Wallet(Money.of(50_000))

    WalletPayment(wallet).pay(Money.of(20_000))

    assert wallet.balance == Money.of(30_000)


def test_wallet_payment_is_declined_when_funds_are_insufficient() -> None:
    with pytest.raises(PaymentDeclinedError):
        WalletPayment(Wallet(Money.of(5_000))).pay(Money.of(20_000))


def test_gift_card_balance_decreases_and_is_enforced() -> None:
    gift_card = GiftCardPayment("bookhub2026", Money.of(25_000))

    gift_card.pay(Money.of(20_000))

    assert gift_card.balance == Money.of(5_000)
    with pytest.raises(PaymentDeclinedError):
        gift_card.pay(Money.of(10_000))


def test_gift_card_code_is_validated() -> None:
    with pytest.raises(InvalidPaymentDetailsError):
        GiftCardPayment("short", Money.of(10_000))
