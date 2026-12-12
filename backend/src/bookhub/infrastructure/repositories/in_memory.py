from datetime import datetime
from uuid import UUID

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Book
from bookhub.domain.purchases.models import Purchase


class InMemoryBookRepository:
    def __init__(self) -> None:
        self._books: dict[UUID, Book] = {}

    def add(self, book: Book) -> None:
        self._books[book.id] = book

    def get(self, book_id: UUID) -> Book | None:
        return self._books.get(book_id)

    def list_all(self) -> list[Book]:
        return list(self._books.values())

    def search_by_title(self, query: str) -> list[Book]:
        needle = query.strip().casefold()
        return sorted(
            (book for book in self._books.values() if needle in book.title.casefold()),
            key=lambda book: book.title,
        )


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[UUID, User] = {}

    def add(self, user: User) -> None:
        self._users[user.id] = user

    def save(self, user: User) -> None:
        self._users[user.id] = user

    def get(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized_email = email.strip().lower()
        return next((user for user in self._users.values() if user.email == normalized_email), None)


class InMemoryPurchaseRepository:
    def __init__(self) -> None:
        self._purchases: list[Purchase] = []

    def add(self, purchase: Purchase) -> None:
        self._purchases.append(purchase)

    def list_by_user(self, user_id: UUID) -> list[Purchase]:
        return [purchase for purchase in self._purchases if purchase.user_id == user_id]

    def has_active_access(self, user_id: UUID, book_id: UUID, at: datetime) -> bool:
        return any(
            purchase.user_id == user_id and purchase.book_id == book_id and purchase.is_active(at)
            for purchase in self._purchases
        )

    def list_all(self) -> list[Purchase]:
        return list(self._purchases)
