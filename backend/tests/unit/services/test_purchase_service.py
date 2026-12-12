from uuid import uuid4

import pytest

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.payments.errors import PaymentDeclinedError
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.purchases.errors import BookAlreadyOwnedError, FreeBookPurchaseError
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)
from bookhub.services.purchase_service import PurchaseService


@pytest.fixture
def books() -> InMemoryBookRepository:
    return InMemoryBookRepository()


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def service(books: InMemoryBookRepository, users: InMemoryUserRepository) -> PurchaseService:
    return PurchaseService(books, users, InMemoryPurchaseRepository())


@pytest.fixture
def reader(users: InMemoryUserRepository) -> User:
    user = User(email="reader@bookhub.uz", full_name="Ali Valiyev")
    user.wallet.top_up(Money.of(100_000))
    users.add(user)
    return user


@pytest.fixture
def paid_book(books: InMemoryBookRepository) -> Book:
    book = Book(title="O'tkan kunlar", price=Money.of(30_000), authors=[Author("Abdulla Qodiriy")])
    books.add(book)
    return book


@pytest.fixture
def free_book(books: InMemoryBookRepository) -> Book:
    book = Book(title="Mehrobdan chayon", price=Money.zero(), authors=[Author("Abdulla Qodiriy")])
    books.add(book)
    return book


def test_purchase_charges_payment_method_and_grants_access(
    service: PurchaseService, reader: User, paid_book: Book
) -> None:
    purchase = service.purchase_book(reader.id, paid_book.id, WalletPayment(reader.wallet))

    assert purchase.price == paid_book.price
    assert reader.wallet.balance == Money.of(70_000)
    assert service.has_access(reader.id, paid_book.id)
    assert service.list_owned_books(reader.id) == [paid_book]


def test_paid_book_is_not_accessible_before_purchase(
    service: PurchaseService, reader: User, paid_book: Book
) -> None:
    assert not service.has_access(reader.id, paid_book.id)


def test_free_book_is_accessible_and_cannot_be_purchased(
    service: PurchaseService, reader: User, free_book: Book
) -> None:
    assert service.has_access(reader.id, free_book.id)
    with pytest.raises(FreeBookPurchaseError):
        service.purchase_book(reader.id, free_book.id, WalletPayment(reader.wallet))


def test_same_book_cannot_be_purchased_twice(
    service: PurchaseService, reader: User, paid_book: Book
) -> None:
    service.purchase_book(reader.id, paid_book.id, WalletPayment(reader.wallet))

    with pytest.raises(BookAlreadyOwnedError):
        service.purchase_book(reader.id, paid_book.id, WalletPayment(reader.wallet))
    assert reader.wallet.balance == Money.of(70_000)


def test_declined_payment_does_not_grant_access(
    service: PurchaseService, users: InMemoryUserRepository, paid_book: Book
) -> None:
    poor_reader = User(email="poor@bookhub.uz", full_name="Vali Aliyev")
    users.add(poor_reader)

    with pytest.raises(PaymentDeclinedError):
        service.purchase_book(poor_reader.id, paid_book.id, WalletPayment(poor_reader.wallet))
    assert not service.has_access(poor_reader.id, paid_book.id)


def test_unknown_user_and_book_are_rejected(
    service: PurchaseService, reader: User, paid_book: Book
) -> None:
    with pytest.raises(UserNotFoundError):
        service.purchase_book(uuid4(), paid_book.id, WalletPayment(reader.wallet))
    with pytest.raises(BookNotFoundError):
        service.purchase_book(reader.id, uuid4(), WalletPayment(reader.wallet))
