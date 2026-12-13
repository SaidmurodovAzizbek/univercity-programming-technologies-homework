import pytest

from bookhub.domain.accounts.errors import InsufficientFundsError, InvalidUserError
from bookhub.domain.accounts.models import Role, User, Wallet
from bookhub.domain.shared.errors import InvalidMoneyError
from bookhub.domain.shared.money import Money


def test_wallet_top_up_and_withdraw() -> None:
    wallet = Wallet()

    wallet.top_up(Money.of(50_000))
    wallet.withdraw(Money.of(20_000))

    assert wallet.balance == Money.of(30_000)


def test_wallet_rejects_withdrawal_above_balance() -> None:
    wallet = Wallet(Money.of(1_000))

    with pytest.raises(InsufficientFundsError):
        wallet.withdraw(Money.of(5_000))
    assert wallet.balance == Money.of(1_000)


def test_wallet_rejects_zero_top_up() -> None:
    with pytest.raises(InvalidMoneyError):
        Wallet().top_up(Money.zero())


def test_user_email_is_normalized() -> None:
    assert User(email="  Ali@BookHub.UZ ", full_name="Ali Valiyev").email == "ali@bookhub.uz"


def test_user_defaults_to_reader_role() -> None:
    user = User(email="ali@bookhub.uz", full_name="Ali Valiyev")

    assert user.role is Role.USER
    assert not user.is_admin


@pytest.mark.parametrize(("email", "full_name"), [("invalid-email", "Ali"), ("a@b.uz", "  ")])
def test_user_rejects_invalid_data(email: str, full_name: str) -> None:
    with pytest.raises(InvalidUserError):
        User(email=email, full_name=full_name)
