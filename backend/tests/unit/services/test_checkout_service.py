from datetime import date
from uuid import UUID, uuid4

import pytest

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.events.bus import EventBus
from bookhub.domain.events.models import BookPurchased, CheckoutCompleted
from bookhub.domain.payments.errors import PaymentDeclinedError
from bookhub.domain.payments.methods import CardPayment, WalletPayment
from bookhub.domain.pricing.access import SEVEN_DAY_RENTAL
from bookhub.domain.pricing.discounts import DiscountCalculator, default_discount_policies
from bookhub.domain.purchases.errors import (
    BookAlreadyOwnedError,
    EmptyCartError,
    FreeBookPurchaseError,
)
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)
from bookhub.services.checkout_service import CheckoutService
from bookhub.services.subscribers.invoice_email import InvoiceEmailSubscriber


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
def event_bus(notifier: InMemoryNotifier) -> EventBus:
    bus = EventBus()
    bus.subscribe(CheckoutCompleted, InvoiceEmailSubscriber(PlainTextInvoiceRenderer(), notifier))
    return bus


@pytest.fixture
def service(books: InMemoryBookRepository, reader: User, event_bus: EventBus) -> CheckoutService:
    users = InMemoryUserRepository()
    users.add(reader)
    return CheckoutService(
        books=books,
        users=users,
        purchases=InMemoryPurchaseRepository(),
        discounts=DiscountCalculator(default_discount_policies()),
        events=event_bus,
    )


def ids_of(books: InMemoryBookRepository, *titles: str) -> list[UUID]:
    return [book.id for book in books.list_all() if book.title in titles]


def test_first_purchase_gets_five_percent_discount(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    result = service.checkout(reader.id, ids_of(books, "Oltin devor"), WalletPayment(reader.wallet))

    assert result.invoice.discount is not None
    assert result.invoice.discount.name == "First purchase"
    assert result.invoice.total == Money.of(19_000)
    assert reader.wallet.balance == Money.of(81_000)


def test_promo_code_has_priority_over_other_discounts(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    result = service.checkout(
        reader.id,
        ids_of(books, "Oltin devor"),
        WalletPayment(reader.wallet),
        promo_code="reader20",
    )

    assert result.invoice.discount is not None
    assert result.invoice.discount.name == "Promo code READER20"
    assert reader.wallet.balance == Money.of(84_000)


def test_three_books_get_bulk_discount(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    ids = ids_of(books, "Nido", "Oltin devor", "Ruhlar isyoni")

    result = service.checkout(reader.id, ids, WalletPayment(reader.wallet))

    assert result.invoice.discount is not None
    assert result.invoice.discount.name == "Bulk purchase"
    assert len(result.purchases) == 3
    assert reader.wallet.balance == Money.of(49_000)


def test_returning_customer_without_promo_pays_full_price(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))

    result = service.checkout(reader.id, ids_of(books, "Oltin devor"), WalletPayment(reader.wallet))

    assert result.invoice.discount is None
    assert reader.wallet.balance == Money.of(70_500)


def test_any_payment_method_can_be_used(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    card = CardPayment("4111111111111111", "Ali Valiyev", date(2099, 12, 31))

    result = service.checkout(reader.id, ids_of(books, "Nido"), card)

    assert result.receipt.reference == "CARD-1111"
    assert reader.wallet.balance == Money.of(100_000)


def test_free_and_owned_books_are_rejected(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    with pytest.raises(FreeBookPurchaseError):
        service.checkout(reader.id, ids_of(books, "Bepul kitob"), WalletPayment(reader.wallet))

    service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))
    with pytest.raises(BookAlreadyOwnedError):
        service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))


def test_invoice_is_sent_to_customer(
    service: CheckoutService,
    books: InMemoryBookRepository,
    reader: User,
    notifier: InMemoryNotifier,
) -> None:
    result = service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))

    [notification] = notifier.sent
    assert notification.recipient == reader.email
    assert result.invoice.number in notification.subject
    assert "Total" in notification.body


def test_empty_cart_and_unknown_book_are_rejected(service: CheckoutService, reader: User) -> None:
    with pytest.raises(EmptyCartError):
        service.checkout(reader.id, [], WalletPayment(reader.wallet))
    with pytest.raises(BookNotFoundError):
        service.checkout(reader.id, [uuid4()], WalletPayment(reader.wallet))


def test_duplicate_books_in_cart_are_charged_once(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    nido = ids_of(books, "Nido")[0]

    result = service.checkout(reader.id, [nido, nido], WalletPayment(reader.wallet))

    assert len(result.purchases) == 1


def test_declined_payment_records_nothing_and_sends_nothing(
    service: CheckoutService,
    books: InMemoryBookRepository,
    reader: User,
    notifier: InMemoryNotifier,
) -> None:
    expired_card = CardPayment("4111111111111111", "Ali Valiyev", date(2000, 1, 31))

    with pytest.raises(PaymentDeclinedError):
        service.checkout(reader.id, ids_of(books, "Nido"), expired_card)

    assert notifier.sent == []
    service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))


def test_book_purchased_event_is_published_for_each_book(
    service: CheckoutService, books: InMemoryBookRepository, reader: User, event_bus: EventBus
) -> None:
    published: list[BookPurchased] = []
    event_bus.subscribe(BookPurchased, published.append)

    service.checkout(reader.id, ids_of(books, "Nido", "Oltin devor"), WalletPayment(reader.wallet))

    assert sorted(event.book_title for event in published) == ["Nido", "Oltin devor"]


def test_rental_is_cheaper_and_expires(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    service.checkout(reader.id, ids_of(books, "Nido"), WalletPayment(reader.wallet))

    result = service.checkout(
        reader.id,
        ids_of(books, "Ruhlar isyoni"),
        WalletPayment(reader.wallet),
        access_plan=SEVEN_DAY_RENTAL,
    )

    [rental] = result.purchases
    assert rental.price == Money.of(9_000)
    assert rental.expires_at is not None
    assert result.invoice.lines[0].description == "Ruhlar isyoni (7-day rental)"


def test_rented_book_cannot_be_rented_again_while_active(
    service: CheckoutService, books: InMemoryBookRepository, reader: User
) -> None:
    nido = ids_of(books, "Nido")
    service.checkout(reader.id, nido, WalletPayment(reader.wallet), access_plan=SEVEN_DAY_RENTAL)

    with pytest.raises(BookAlreadyOwnedError):
        service.checkout(reader.id, nido, WalletPayment(reader.wallet))
