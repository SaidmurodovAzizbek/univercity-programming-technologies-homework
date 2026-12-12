from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID, uuid4

from bookhub.domain.accounts.errors import InsufficientFundsError, InvalidUserError
from bookhub.domain.shared.entity import Entity
from bookhub.domain.shared.errors import InvalidMoneyError
from bookhub.domain.shared.money import Money


class Role(StrEnum):
    ADMIN = "admin"
    USER = "user"


class Wallet:
    def __init__(self, balance: Money | None = None) -> None:
        self._balance = balance or Money.zero()

    @property
    def balance(self) -> Money:
        return self._balance

    def top_up(self, amount: Money) -> None:
        if amount.is_zero:
            raise InvalidMoneyError("Top-up amount must be greater than zero")
        self._balance += amount

    def withdraw(self, amount: Money) -> None:
        if self._balance < amount:
            raise InsufficientFundsError(
                f"Wallet balance {self._balance} is less than requested {amount}"
            )
        self._balance -= amount


@dataclass(eq=False)
class User(Entity):
    email: str
    full_name: str
    role: Role = Role.USER
    wallet: Wallet = field(default_factory=Wallet, repr=False)
    password_hash: str | None = field(default=None, repr=False)
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.email = self.email.strip().lower()
        if "@" not in self.email:
            raise InvalidUserError(f"Invalid email address: {self.email}")
        if not self.full_name.strip():
            raise InvalidUserError("User full name cannot be empty")

    @property
    def is_admin(self) -> bool:
        return self.role is Role.ADMIN

    @property
    def has_password(self) -> bool:
        return self.password_hash is not None
