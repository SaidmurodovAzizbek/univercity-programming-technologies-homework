from uuid import UUID

from bookhub.domain.accounts.errors import DuplicateEmailError, UserNotFoundError
from bookhub.domain.accounts.models import Role, User
from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.shared.money import Money


class AccountService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, email: str, full_name: str, role: Role = Role.USER) -> User:
        user = User(email=email, full_name=full_name, role=role)
        if self._users.get_by_email(user.email) is not None:
            raise DuplicateEmailError(user.email)
        self._users.add(user)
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
