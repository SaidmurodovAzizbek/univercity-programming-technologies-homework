from collections.abc import Callable, Sequence
from uuid import UUID

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.events.bus import BufferedEventPublisher, EventPublisher
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.pricing.access import AccessPlan
from bookhub.domain.pricing.discounts import DiscountCalculator
from bookhub.services.checkout_service import CheckoutResult, CheckoutService
from bookhub.services.unit_of_work import UnitOfWork


class OrderService:
    def __init__(
        self,
        unit_of_work: Callable[[], UnitOfWork],
        discounts: DiscountCalculator,
        events: EventPublisher,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._discounts = discounts
        self._events = events

    def place_order(
        self,
        user_id: UUID,
        book_ids: Sequence[UUID],
        promo_code: str | None = None,
        access_plan: AccessPlan | None = None,
    ) -> CheckoutResult:
        pending_events = BufferedEventPublisher()
        with self._unit_of_work() as uow:
            customer = uow.users.get(user_id)
            if customer is None:
                raise UserNotFoundError(user_id)
            checkout = CheckoutService(
                uow.books, uow.users, uow.purchases, self._discounts, pending_events
            )
            result = checkout.checkout(
                user_id, book_ids, WalletPayment(customer.wallet), promo_code, access_plan
            )
            uow.users.save(customer)
            uow.commit()
        pending_events.release_to(self._events)
        return result
