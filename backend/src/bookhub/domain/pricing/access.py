from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal

from bookhub.domain.catalog.models import Book
from bookhub.domain.shared.errors import DomainError
from bookhub.domain.shared.money import Money


class InvalidAccessPlanError(DomainError):
    pass


class AccessPlan(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def price_for(self, base_price: Money) -> Money: ...

    @abstractmethod
    def expires_at(self, start: datetime) -> datetime | None: ...


class PermanentAccess(AccessPlan):
    @property
    def name(self) -> str:
        return "Permanent access"

    def price_for(self, base_price: Money) -> Money:
        return base_price

    def expires_at(self, start: datetime) -> datetime | None:
        return None


class RentalAccess(AccessPlan):
    def __init__(self, days: int, price_rate: Decimal) -> None:
        if days <= 0:
            raise InvalidAccessPlanError(f"Rental period must be positive, got {days}")
        if not Decimal(0) < price_rate < Decimal(1):
            raise InvalidAccessPlanError(f"Rental rate must be between 0 and 1, got {price_rate}")
        self._days = days
        self._price_rate = price_rate

    @property
    def name(self) -> str:
        return f"{self._days}-day rental"

    def price_for(self, base_price: Money) -> Money:
        return base_price * self._price_rate

    def expires_at(self, start: datetime) -> datetime | None:
        return start + timedelta(days=self._days)


SEVEN_DAY_RENTAL = RentalAccess(days=7, price_rate=Decimal("0.30"))
THIRTY_DAY_RENTAL = RentalAccess(days=30, price_rate=Decimal("0.50"))


@dataclass(frozen=True, slots=True)
class AccessQuote:
    book_title: str
    plan_name: str
    price: Money
    expires_at: datetime | None


class AccessPricer:
    def __init__(self, plan: AccessPlan) -> None:
        self._plan = plan

    @property
    def plan(self) -> AccessPlan:
        return self._plan

    def change_plan(self, plan: AccessPlan) -> None:
        self._plan = plan

    def quote(self, book: Book, now: datetime) -> AccessQuote:
        return AccessQuote(
            book_title=book.title,
            plan_name=self._plan.name,
            price=self._plan.price_for(book.price),
            expires_at=self._plan.expires_at(now),
        )
