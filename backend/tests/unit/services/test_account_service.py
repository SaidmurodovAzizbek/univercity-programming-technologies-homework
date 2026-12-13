from uuid import uuid4

import pytest

from bookhub.domain.accounts.errors import DuplicateEmailError, UserNotFoundError
from bookhub.domain.accounts.models import Role
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryUserRepository
from bookhub.services.account_service import AccountService


@pytest.fixture
def service() -> AccountService:
    return AccountService(InMemoryUserRepository())


def test_register_and_get_user(service: AccountService) -> None:
    user = service.register("admin@bookhub.uz", "Administrator", Role.ADMIN)

    assert service.get_user(user.id) is user
    assert user.is_admin


def test_duplicate_email_is_rejected_case_insensitively(service: AccountService) -> None:
    service.register("reader@bookhub.uz", "Ali Valiyev")

    with pytest.raises(DuplicateEmailError):
        service.register("READER@bookhub.uz", "Boshqa foydalanuvchi")


def test_top_up_wallet_returns_new_balance(service: AccountService) -> None:
    user = service.register("reader@bookhub.uz", "Ali Valiyev")

    assert service.top_up_wallet(user.id, Money.of(40_000)) == Money.of(40_000)


def test_unknown_user_is_rejected(service: AccountService) -> None:
    with pytest.raises(UserNotFoundError):
        service.get_user(uuid4())
