from uuid import UUID

import pytest

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.purchases.errors import BookAlreadyOwnedError, FreeBookPurchaseError
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)
from bookhub.services.checkout_manager import CheckoutManager


@pytest.fixture
def books() -> InMemoryBookRepository:
    repository = InMemoryBookRepository()
    author = Author("Erkin Vohidov")
    for title, price in [("Nido", 10_000), ("Oltin devor", 20_000), ("Ruhlar isyoni", 30_000)]:
        repository.add(Book(title=title, price=Money.of(price), authors=[author]))
    repository.add(Book(title="Bepul kitob", price=Money.zero(), authors=[author]))
    return repository


@pytest.fixture
def reader() -> User:
    user = User(email="reader@bookhub.uz", full_name="Ali Valiyev")
    user.wallet.top_up(Money.of(100_000))
    return user


@pytest.fixture
def notifier() -> InMemoryNotifier:
    return InMemoryNotifier()


@pytest.fixture
def manager(
    books: InMemoryBookRepository, reader: User, notifier: InMemoryNotifier
) -> CheckoutManager:
    users = InMemoryUserRepository()
    users.add(reader)
    return CheckoutManager(books, users, InMemoryPurchaseRepository(), notifier=notifier)


def book_id(books: InMemoryBookRepository, title: str) -> UUID:
    return next(book.id for book in books.list_all() if book.title == title)


def test_first_purchase_gets_five_percent_discount(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    invoice = manager.checkout(reader.id, [book_id(books, "Oltin devor")], "wallet", {})

    assert "First purchase" in invoice
    assert "19,000.00 UZS" in invoice
    assert reader.wallet.balance == Money.of(81_000)


def test_promo_code_has_priority_over_other_discounts(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    invoice = manager.checkout(
        reader.id,
        [book_id(books, "Oltin devor")],
        "wallet",
        {},
        promo_code="READER20",
    )

    assert "Promo code READER20" in invoice
    assert reader.wallet.balance == Money.of(84_000)


def test_three_books_get_bulk_discount(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    ids = [book_id(books, title) for title in ("Nido", "Oltin devor", "Ruhlar isyoni")]

    invoice = manager.checkout(reader.id, ids, "wallet", {})

    assert "Bulk purchase" in invoice
    assert reader.wallet.balance == Money.of(49_000)


def test_returning_customer_without_promo_pays_full_price(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    manager.checkout(reader.id, [book_id(books, "Nido")], "wallet", {})

    invoice = manager.checkout(reader.id, [book_id(books, "Oltin devor")], "wallet", {})

    assert "Discount" not in invoice
    assert reader.wallet.balance == Money.of(70_500)


def test_card_payment_details_are_used(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    card = {"number": "4111111111111111", "holder": "Ali Valiyev", "expires_on": "2099-12-31"}

    manager.checkout(reader.id, [book_id(books, "Nido")], "card", card)

    assert reader.wallet.balance == Money.of(100_000)


def test_free_and_owned_books_are_rejected(
    manager: CheckoutManager, books: InMemoryBookRepository, reader: User
) -> None:
    with pytest.raises(FreeBookPurchaseError):
        manager.checkout(reader.id, [book_id(books, "Bepul kitob")], "wallet", {})

    manager.checkout(reader.id, [book_id(books, "Nido")], "wallet", {})
    with pytest.raises(BookAlreadyOwnedError):
        manager.checkout(reader.id, [book_id(books, "Nido")], "wallet", {})


def test_invoice_is_sent_to_customer(
    manager: CheckoutManager,
    books: InMemoryBookRepository,
    reader: User,
    notifier: InMemoryNotifier,
) -> None:
    invoice = manager.checkout(reader.id, [book_id(books, "Nido")], "wallet", {})

    [notification] = notifier.sent
    assert notification.recipient == reader.email
    assert notification.body == invoice
