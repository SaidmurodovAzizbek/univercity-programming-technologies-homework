from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.accounts.models import User
from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Book
from bookhub.domain.catalog.repositories import BookRepository
from bookhub.domain.invoices.models import Invoice
from bookhub.domain.invoices.renderer import InvoiceRenderer
from bookhub.domain.notifications.models import Notification
from bookhub.domain.notifications.notifier import Notifier
from bookhub.domain.payments.methods import PaymentMethod
from bookhub.domain.payments.receipts import PaymentReceipt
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


class CheckoutService:
    def __init__(
        self,
        books: BookRepository,
        users: UserRepository,
        purchases: PurchaseRepository,
        discounts: DiscountCalculator,
        invoice_renderer: InvoiceRenderer,
        notifier: Notifier,
    ) -> None:
        self._books = books
        self._users = users
        self._purchases = purchases
        self._discounts = discounts
        self._invoice_renderer = invoice_renderer
        self._notifier = notifier

    def checkout(
        self,
        user_id: UUID,
        book_ids: Sequence[UUID],
        payment_method: PaymentMethod,
        promo_code: str | None = None,
    ) -> CheckoutResult:
        user = self._get_user(user_id)
        books = self._collect_purchasable_books(user_id, book_ids)
        invoice = Invoice.issue(user, books, self._calculate_discount(user_id, books, promo_code))

        receipt = payment_method.pay(invoice.total)
        purchases = self._record_purchases(user_id, books, receipt)
        self._send_invoice(user, invoice)
        return CheckoutResult(invoice=invoice, receipt=receipt, purchases=purchases)

    def _get_user(self, user_id: UUID) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def _collect_purchasable_books(self, user_id: UUID, book_ids: Sequence[UUID]) -> list[Book]:
        unique_ids = list(dict.fromkeys(book_ids))
        if not unique_ids:
            raise EmptyCartError
        books = []
        for book_id in unique_ids:
            book = self._books.get(book_id)
            if book is None:
                raise BookNotFoundError(book_id)
            ensure_book_is_purchasable(book, user_id, self._purchases)
            books.append(book)
        return books

    def _calculate_discount(
        self, user_id: UUID, books: list[Book], promo_code: str | None
    ) -> AppliedDiscount | None:
        context = DiscountContext(
            subtotal=sum((book.price for book in books), Money.zero()),
            item_count=len(books),
            previous_purchase_count=len(self._purchases.list_by_user(user_id)),
            promo_code=promo_code,
        )
        return self._discounts.calculate(context)

    def _record_purchases(
        self, user_id: UUID, books: list[Book], receipt: PaymentReceipt
    ) -> tuple[Purchase, ...]:
        purchases = tuple(
            Purchase(user_id=user_id, book_id=book.id, price=book.price, receipt=receipt)
            for book in books
        )
        for purchase in purchases:
            self._purchases.add(purchase)
        return purchases

    def _send_invoice(self, user: User, invoice: Invoice) -> None:
        self._notifier.send(
            Notification(
                recipient=user.email,
                subject=f"BookHub invoice {invoice.number}",
                body=self._invoice_renderer.render(invoice),
            )
        )
