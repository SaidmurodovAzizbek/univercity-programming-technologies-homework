from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal

from bookhub.domain.shared.errors import DomainError
from bookhub.domain.shared.money import Money


class InvalidDiscountError(DomainError):
    pass


@dataclass(frozen=True, slots=True)
class DiscountContext:
    subtotal: Money
    item_count: int
    previous_purchase_count: int
    promo_code: str | None = None


@dataclass(frozen=True, slots=True)
class AppliedDiscount:
    name: str
    amount: Money


class DiscountPolicy(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def is_applicable(self, context: DiscountContext) -> bool: ...

    @abstractmethod
    def calculate(self, context: DiscountContext) -> Money: ...

    def apply(self, context: DiscountContext) -> AppliedDiscount:
        return AppliedDiscount(name=self.name, amount=self.calculate(context))


class PercentageDiscountPolicy(DiscountPolicy, ABC):
    def __init__(self, rate: Decimal) -> None:
        if not Decimal(0) < rate < Decimal(1):
            raise InvalidDiscountError(f"Discount rate must be between 0 and 1, got {rate}")
        self._rate = rate

    @property
    def rate(self) -> Decimal:
        return self._rate

    def calculate(self, context: DiscountContext) -> Money:
        return context.subtotal * self._rate


class PromoCodeDiscount(PercentageDiscountPolicy):
    def __init__(self, code: str, rate: Decimal) -> None:
        super().__init__(rate)
        self._code = code.strip().upper()

    @property
    def name(self) -> str:
        return f"Promo code {self._code}"

    def is_applicable(self, context: DiscountContext) -> bool:
        return context.promo_code is not None and context.promo_code.upper() == self._code


class BulkPurchaseDiscount(PercentageDiscountPolicy):
    def __init__(self, min_items: int = 3, rate: Decimal = Decimal("0.15")) -> None:
        super().__init__(rate)
        self._min_items = min_items

    @property
    def name(self) -> str:
        return "Bulk purchase"

    def is_applicable(self, context: DiscountContext) -> bool:
        return context.item_count >= self._min_items


class FirstPurchaseDiscount(PercentageDiscountPolicy):
    def __init__(self, rate: Decimal = Decimal("0.05")) -> None:
        super().__init__(rate)

    @property
    def name(self) -> str:
        return "First purchase"

    def is_applicable(self, context: DiscountContext) -> bool:
        return context.previous_purchase_count == 0


class DiscountCalculator:
    def __init__(self, policies: Sequence[DiscountPolicy]) -> None:
        self._policies = tuple(policies)

    def calculate(self, context: DiscountContext) -> AppliedDiscount | None:
        policy = next((p for p in self._policies if p.is_applicable(context)), None)
        return policy.apply(context) if policy else None


def default_discount_policies() -> list[DiscountPolicy]:
    return [
        PromoCodeDiscount("BOOKHUB10", Decimal("0.10")),
        PromoCodeDiscount("READER20", Decimal("0.20")),
        BulkPurchaseDiscount(),
        FirstPurchaseDiscount(),
    ]
