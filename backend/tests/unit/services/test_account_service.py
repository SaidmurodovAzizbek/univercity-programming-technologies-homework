from uuid import uuid4

import pytest

from bookhub.domain.accounts.errors import (
    DuplicateEmailError,
    InvalidCredentialsError,
    UserNotFoundError,
)
from bookhub.domain.accounts.models import Role
from bookhub.domain.accounts.security import WeakPasswordError
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryUserRepository
from bookhub.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from bookhub.services.account_service import AccountService

PASSWORD = "Kitobxon2026"
FAST_HASHER = Argon2PasswordHasher(time_cost=1, memory_cost_kib=8 * 1024, parallelism=1)


@pytest.fixture
def service() -> AccountService:
    return AccountService(InMemoryUserRepository(), FAST_HASHER)


def test_register_and_get_user(service: AccountService) -> None:
    user = service.register("admin@bookhub.uz", "Administrator", PASSWORD, Role.ADMIN)

    assert service.get_user(user.id) is user
    assert user.is_admin


def test_duplicate_email_is_rejected_case_insensitively(service: AccountService) -> None:
    service.register("reader@bookhub.uz", "Ali Valiyev", PASSWORD)

    with pytest.raises(DuplicateEmailError):
        service.register("READER@bookhub.uz", "Boshqa foydalanuvchi", PASSWORD)


def test_top_up_wallet_returns_new_balance(service: AccountService) -> None:
    user = service.register("reader@bookhub.uz", "Ali Valiyev", PASSWORD)

    assert service.top_up_wallet(user.id, Money.of(40_000)) == Money.of(40_000)


def test_unknown_user_is_rejected(service: AccountService) -> None:
    with pytest.raises(UserNotFoundError):
        service.get_user(uuid4())


def test_password_is_stored_as_argon2_hash(service: AccountService) -> None:
    user = service.register("reader@bookhub.uz", "Ali Valiyev", PASSWORD)

    assert user.password_hash is not None
    assert user.password_hash.startswith("$argon2id$")
    assert PASSWORD not in user.password_hash


def test_same_password_gets_different_salts(service: AccountService) -> None:
    first = service.register("a@bookhub.uz", "A", PASSWORD)
    second = service.register("b@bookhub.uz", "B", PASSWORD)

    assert first.password_hash != second.password_hash


def test_authenticate_accepts_correct_password(service: AccountService) -> None:
    user = service.register("reader@bookhub.uz", "Ali Valiyev", PASSWORD)

    assert service.authenticate(" READER@bookhub.uz ", PASSWORD) is user


@pytest.mark.parametrize(
    ("email", "password"),
    [("reader@bookhub.uz", "Notogri2026"), ("unknown@bookhub.uz", PASSWORD)],
    ids=["wrong-password", "unknown-email"],
)
def test_authenticate_rejects_bad_credentials(
    service: AccountService, email: str, password: str
) -> None:
    service.register("reader@bookhub.uz", "Ali Valiyev", PASSWORD)

    with pytest.raises(InvalidCredentialsError):
        service.authenticate(email, password)


def test_outdated_hash_is_upgraded_on_login() -> None:
    users = InMemoryUserRepository()
    AccountService(users, FAST_HASHER).register("reader@bookhub.uz", "Ali", PASSWORD)
    stronger = Argon2PasswordHasher(time_cost=2, memory_cost_kib=8 * 1024, parallelism=1)

    user = AccountService(users, stronger).authenticate("reader@bookhub.uz", PASSWORD)

    assert not stronger.needs_rehash(user.password_hash)


@pytest.mark.parametrize("password", ["short1", "onlyletters", "1234567890"])
def test_weak_passwords_are_rejected(service: AccountService, password: str) -> None:
    with pytest.raises(WeakPasswordError):
        service.register("reader@bookhub.uz", "Ali Valiyev", password)
