from uuid import UUID

from bookhub.domain.accounts.errors import (
    DuplicateEmailError,
    InvalidCredentialsError,
    UserNotFoundError,
)
from bookhub.domain.accounts.models import Role, User
from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.accounts.security import PasswordHasher, ensure_password_is_strong
from bookhub.domain.shared.money import Money


class AccountService:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self._users = users
        self._hasher = hasher

    def register(self, email: str, full_name: str, password: str, role: Role = Role.USER) -> User:
        ensure_password_is_strong(password)
        user = User(email=email, full_name=full_name, role=role)
        if self._users.get_by_email(user.email) is not None:
            raise DuplicateEmailError(user.email)
        user.password_hash = self._hasher.hash(password)
        self._users.add(user)
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self._users.get_by_email(email)
        if user is None or user.password_hash is None:
            raise InvalidCredentialsError
        if not self._hasher.verify(user.password_hash, password):
            raise InvalidCredentialsError
        if self._hasher.needs_rehash(user.password_hash):
            user.password_hash = self._hasher.hash(password)
            self._users.save(user)
        return user

    def get_user(self, user_id: UUID) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def top_up_wallet(self, user_id: UUID, amount: Money) -> Money:
        user = self.get_user(user_id)
        user.wallet.top_up(amount)
        self._users.save(user)
        return user.wallet.balance
