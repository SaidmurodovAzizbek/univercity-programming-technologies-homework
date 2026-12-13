from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bookhub.domain.accounts.models import Role, User
from bookhub.domain.catalog.editions import AudioEdition, EditionFormat, PdfEdition
from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.events.bus import EventBus
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.payments.receipts import PaymentMethodType, PaymentReceipt
from bookhub.domain.pricing.access import SEVEN_DAY_RENTAL
from bookhub.domain.pricing.discounts import DiscountCalculator
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.repositories import (
    SqlAlchemyBookRepository,
    SqlAlchemyPurchaseRepository,
    SqlAlchemyUserRepository,
)
from bookhub.services.checkout_service import CheckoutService

NOW = datetime(2026, 12, 13, 10, 0, tzinfo=UTC)


def make_book(title: str = "O'tkan kunlar", author: Author | None = None) -> Book:
    return Book(
        title=title,
        price=Money.of(35_000),
        authors=[author or Author("Abdulla Qodiriy")],
        genres=[Genre(f"Roman {title}")],
        published_year=1926,
        isbn="978-9943-01-001-1" if author is None else None,
    )


def make_user(session: Session) -> User:
    user = User(
        email="Aziz@BookHub.uz",
        full_name="Aziz Karimov",
        role=Role.ADMIN,
        password_hash="$argon2id$v=19$m=8192,t=1,p=1$c2FsdA$aGFzaA",
    )
    user.wallet.top_up(Money.of(100_000))
    SqlAlchemyUserRepository(session).add(user)
    return user


def test_book_round_trip_keeps_relations_and_editions(session: Session) -> None:
    book = make_book()
    book.add_edition(PdfEdition(page_count=420))
    book.add_edition(AudioEdition(duration=timedelta(hours=14), bitrate_kbps=64))
    SqlAlchemyBookRepository(session).add(book)
    session.commit()
    session.expunge_all()

    loaded = SqlAlchemyBookRepository(session).get(book.id)

    assert loaded == book
    assert loaded.title == "O'tkan kunlar"
    assert loaded.price == Money.of(35_000)
    assert loaded.isbn == "9789943010011"
    assert [author.full_name for author in loaded.authors] == ["Abdulla Qodiriy"]
    assert set(loaded.available_formats) == {EditionFormat.PDF, EditionFormat.AUDIO}


def test_shared_author_is_stored_once(session: Session) -> None:
    author = Author("O'tkir Hoshimov")
    books = SqlAlchemyBookRepository(session)
    books.add(make_book("Dunyoning ishlari", author))
    books.add(make_book("Ikki eshik orasi", author))

    titles = [book.title for book in books.list_all()]

    assert titles == ["Dunyoning ishlari", "Ikki eshik orasi"]
    assert {book.authors[0].id for book in books.list_all()} == {author.id}


def test_duplicate_isbn_is_rejected_by_database(session: Session) -> None:
    books = SqlAlchemyBookRepository(session)
    books.add(make_book())

    with pytest.raises(IntegrityError):
        books.add(make_book())


def test_user_is_found_by_email_and_wallet_is_saved(session: Session) -> None:
    users = SqlAlchemyUserRepository(session)
    user = make_user(session)

    user.wallet.withdraw(Money.of(40_000))
    users.save(user)
    session.commit()
    session.expunge_all()

    loaded = users.get_by_email(" aziz@bookhub.uz ")
    assert loaded is not None
    assert loaded.role is Role.ADMIN
    assert loaded.password_hash == user.password_hash
    assert loaded.wallet.balance == Money.of(60_000)


def test_purchases_with_same_receipt_share_one_order(session: Session) -> None:
    user = make_user(session)
    first, second = make_book("A", Author("X")), make_book("B", Author("Y"))
    books = SqlAlchemyBookRepository(session)
    books.add(first)
    books.add(second)
    receipt = PaymentReceipt(PaymentMethodType.WALLET, Money.of(70_000), "WALLET", paid_at=NOW)
    purchases = SqlAlchemyPurchaseRepository(session)

    for book in (first, second):
        purchases.add(Purchase(user.id, book.id, book.price, receipt))
    session.commit()
    session.expunge_all()

    loaded = purchases.list_by_user(user.id)
    assert {purchase.book_id for purchase in loaded} == {first.id, second.id}
    assert {purchase.receipt.transaction_id for purchase in loaded} == {receipt.transaction_id}
    assert loaded[0].purchased_at == NOW


def test_expired_rental_gives_no_access(session: Session) -> None:
    user = make_user(session)
    book = make_book()
    SqlAlchemyBookRepository(session).add(book)
    purchases = SqlAlchemyPurchaseRepository(session)
    receipt = PaymentReceipt(PaymentMethodType.WALLET, Money.of(10_500), "WALLET", paid_at=NOW)
    expires_at = NOW + timedelta(days=7)
    purchases.add(Purchase(user.id, book.id, Money.of(10_500), receipt, expires_at=expires_at))

    assert purchases.has_active_access(user.id, book.id, NOW + timedelta(days=6))
    assert not purchases.has_active_access(user.id, book.id, expires_at)


def test_checkout_service_works_with_sql_repositories(session: Session) -> None:
    user = make_user(session)
    book = make_book()
    books = SqlAlchemyBookRepository(session)
    books.add(book)
    users = SqlAlchemyUserRepository(session)
    purchases = SqlAlchemyPurchaseRepository(session)
    checkout = CheckoutService(books, users, purchases, DiscountCalculator([]), EventBus())

    result = checkout.checkout(
        user.id, [book.id], WalletPayment(user.wallet), access_plan=SEVEN_DAY_RENTAL
    )
    users.save(user)
    session.commit()

    assert result.invoice.total == Money.of(10_500)
    assert purchases.has_active_access(user.id, book.id, datetime.now(UTC))
    assert users.get(user.id).wallet.balance == Money.of(89_500)


def test_search_by_title_finds_matching_books(session: Session) -> None:
    books = SqlAlchemyBookRepository(session)
    books.add(make_book("O'tkan kunlar", Author("Abdulla Qodiriy")))
    books.add(make_book("Kecha va kunduz", Author("Cho'lpon")))

    assert [book.title for book in books.search_by_title("kunduz")] == ["Kecha va kunduz"]
