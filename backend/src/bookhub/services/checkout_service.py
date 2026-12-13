from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.accounts.models import User
from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Book
from bookhub.domain.catalog.repositories import BookRepository
from bookhub.domain.events.bus import EventPublisher
from bookhub.domain.events.models import BookPurchased, CheckoutCompleted
from bookhub.domain.invoices.models import Invoice, InvoiceLine
from bookhub.domain.payments.methods import PaymentMethod
from bookhub.domain.payments.receipts import PaymentReceipt
from bookhub.domain.pricing.access import AccessPlan, PermanentAccess
from bookhub.domain.pricing.discounts import AppliedDiscount, DiscountCalculator, DiscountContext
from bookhub.domain.purchases.eligibility import ensure_book_is_purchasable
from bookhub.domain.purchases.errors import EmptyCartError
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.purchases.repositories import PurchaseRepository
from bookhub.domain.shared.money import Money


@dataclass(frozen=True, slots=True)
class CheckoutResult:
    invoice: Invoice
    receipt: PaymentReceipt
    purchases: tuple[Purchase, ...]


@dataclass(frozen=True, slots=True)
class _CartItem:
    book: Book
    price: Money


class CheckoutService:
    def __init__(
        self,
        books: BookRepository,
        users: UserRepository,
        purchases: PurchaseRepository,
        discounts: DiscountCalculator,
        events: EventPublisher,
    ) -> None:
        self._books = books
        self._users = users
        self._purchases = purchases
        self._discounts = discounts
        self._events = events

    def checkout(
        self,
        user_id: UUID,
        book_ids: Sequence[UUID],
        payment_method: PaymentMethod,
        promo_code: str | None = None,
        access_plan: AccessPlan | None = None,
    ) -> CheckoutResult:
        plan = access_plan or PermanentAccess()
        now = datetime.now(UTC)
        user = self._get_user(user_id)
        items = [
            _CartItem(book=book, price=plan.price_for(book.price))
            for book in self._collect_purchasable_books(user_id, book_ids, now)
        ]
        invoice = Invoice.issue(
            user,
            (InvoiceLine(f"{item.book.title} ({plan.name})", item.price) for item in items),
            self._calculate_discount(user_id, items, promo_code),
        )

        receipt = payment_method.pay(invoice.total)
        purchases = self._record_purchases(user_id, items, receipt, plan.expires_at(now))
        self._publish_events(user, items, invoice)
        return CheckoutResult(invoice=invoice, receipt=receipt, purchases=purchases)

    def _get_user(self, user_id: UUID) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def _collect_purchasable_books(
        self, user_id: UUID, book_ids: Sequence[UUID], now: datetime
    ) -> list[Book]:
        unique_ids = list(dict.fromkeys(book_ids))
        if not unique_ids:
            raise EmptyCartError
        books = []
        for book_id in unique_ids:
            book = self._books.get(book_id)
            if book is None:
                raise BookNotFoundError(book_id)
            ensure_book_is_purchasable(book, user_id, self._purchases, now)
            books.append(book)
        return books

    def _calculate_discount(
        self, user_id: UUID, items: list[_CartItem], promo_code: str | None
    ) -> AppliedDiscount | None:
        context = DiscountContext(
            subtotal=sum((item.price for item in items), Money.zero()),
            item_count=len(items),
            previous_purchase_count=len(self._purchases.list_by_user(user_id)),
            promo_code=promo_code,
        )
        return self._discounts.calculate(context)

    def _record_purchases(
        self,
        user_id: UUID,
        items: list[_CartItem],
        receipt: PaymentReceipt,
        expires_at: datetime | None,
    ) -> tuple[Purchase, ...]:
        purchases = tuple(
            Purchase(
                user_id=user_id,
                book_id=item.book.id,
                price=item.price,
                receipt=receipt,
                expires_at=expires_at,
            )
            for item in items
        )
        for purchase in purchases:
            self._purchases.add(purchase)
        return purchases

    def _publish_events(self, user: User, items: list[_CartItem], invoice: Invoice) -> None:
        for item in items:
            self._events.publish(
                BookPurchased(
                    user_id=user.id,
                    book_id=item.book.id,
                    book_title=item.book.title,
                    price=item.price,
                )
            )
        self._events.publish(
            CheckoutCompleted(user_id=user.id, customer_email=user.email, invoice=invoice)
        )
