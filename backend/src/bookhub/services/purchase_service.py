from uuid import UUID

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Book
from bookhub.domain.catalog.repositories import BookRepository
from bookhub.domain.payments.methods import PaymentMethod
from bookhub.domain.purchases.errors import BookAlreadyOwnedError, FreeBookPurchaseError
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.purchases.repositories import PurchaseRepository


class PurchaseService:
    def __init__(
        self,
        books: BookRepository,
        users: UserRepository,
        purchases: PurchaseRepository,
    ) -> None:
        self._books = books
        self._users = users
        self._purchases = purchases

    def purchase_book(
        self, user_id: UUID, book_id: UUID, payment_method: PaymentMethod
    ) -> Purchase:
        self._ensure_user_exists(user_id)
        book = self._get_book(book_id)
        if book.is_free:
            raise FreeBookPurchaseError(book_id)
        if self._purchases.exists(user_id, book_id):
            raise BookAlreadyOwnedError(user_id, book_id)

        receipt = payment_method.pay(book.price)
        purchase = Purchase(user_id=user_id, book_id=book_id, price=book.price, receipt=receipt)
        self._purchases.add(purchase)
        return purchase

    def has_access(self, user_id: UUID, book_id: UUID) -> bool:
        book = self._get_book(book_id)
        return book.is_free or self._purchases.exists(user_id, book_id)

    def list_owned_books(self, user_id: UUID) -> list[Book]:
        self._ensure_user_exists(user_id)
        return [
            self._get_book(purchase.book_id) for purchase in self._purchases.list_by_user(user_id)
        ]

    def _get_book(self, book_id: UUID) -> Book:
        book = self._books.get(book_id)
        if book is None:
            raise BookNotFoundError(book_id)
        return book

    def _ensure_user_exists(self, user_id: UUID) -> None:
        if self._users.get(user_id) is None:
            raise UserNotFoundError(user_id)
