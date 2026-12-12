from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from bookhub.domain.accounts.security import PasswordHasher
from bookhub.domain.catalog.editions import AudioEdition, EpubEdition, PdfEdition
from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.events.bus import EventBus
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.pricing.access import SEVEN_DAY_RENTAL
from bookhub.domain.pricing.discounts import DiscountCalculator, default_discount_policies
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.models import BookRecord
from bookhub.infrastructure.persistence.repositories import (
    SqlAlchemyBookRepository,
    SqlAlchemyPurchaseRepository,
    SqlAlchemyUserRepository,
)
from bookhub.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from bookhub.services.account_service import AccountService
from bookhub.services.checkout_service import CheckoutService

SEED_PASSWORD = "Kitobxon2026"


@dataclass(frozen=True, slots=True)
class SeedSummary:
    books: int
    users: int
    purchases: int


def seed_database(session: Session, hasher: PasswordHasher | None = None) -> SeedSummary | None:
    if session.scalar(select(func.count()).select_from(BookRecord)):
        return None

    books = SqlAlchemyBookRepository(session)
    users = SqlAlchemyUserRepository(session)
    purchases = SqlAlchemyPurchaseRepository(session)
    catalog = _build_catalog()
    for book in catalog:
        books.add(book)

    accounts = AccountService(users, hasher or Argon2PasswordHasher())
    readers = [
        accounts.register("aziz@bookhub.uz", "Aziz Karimov", SEED_PASSWORD),
        accounts.register("malika@bookhub.uz", "Malika Rahimova", SEED_PASSWORD),
        accounts.register("javlon@bookhub.uz", "Javlon Toshmatov", SEED_PASSWORD),
    ]
    for reader in readers:
        accounts.top_up_wallet(reader.id, Money.of(200_000))
    readers = [accounts.get_user(reader.id) for reader in readers]

    checkout = CheckoutService(
        books=books,
        users=users,
        purchases=purchases,
        discounts=DiscountCalculator(default_discount_policies()),
        events=EventBus(),
    )
    paid_books = [book.id for book in catalog if not book.is_free]
    checkout.checkout(readers[0].id, paid_books[:3], WalletPayment(readers[0].wallet))
    checkout.checkout(
        readers[1].id,
        paid_books[1:2],
        WalletPayment(readers[1].wallet),
        access_plan=SEVEN_DAY_RENTAL,
    )
    for reader in readers[:2]:
        users.save(reader)

    session.commit()
    return SeedSummary(books=len(catalog), users=len(readers), purchases=len(purchases.list_all()))


def _build_catalog() -> list[Book]:
    qodiriy = Author("Abdulla Qodiriy")
    cholpon = Author("Cho'lpon")
    vohidov = Author("Erkin Vohidov")
    oripov = Author("Abdulla Oripov")
    hoshimov = Author("O'tkir Hoshimov")
    novel = Genre("Roman")
    poetry = Genre("She'riyat")
    story = Genre("Qissa")
    classic = Genre("Klassika")

    books = [
        Book(
            "O'tkan kunlar",
            Money.of(35_000),
            [qodiriy],
            [novel, classic],
            published_year=1926,
            isbn="978-9943-01-001-1",
        ),
        Book(
            "Mehrobdan chayon", Money.of(30_000), [qodiriy], [novel, classic], published_year=1929
        ),
        Book("Kecha va kunduz", Money.of(28_000), [cholpon], [novel, classic], published_year=1936),
        Book("Ruhlar isyoni", Money.of(20_000), [vohidov], [poetry]),
        Book("Nido", Money.zero(), [vohidov], [poetry]),
        Book("Haj daftari", Money.of(18_000), [oripov], [poetry]),
        Book("Dunyoning ishlari", Money.of(25_000), [hoshimov], [story]),
        Book("Ikki eshik orasi", Money.of(40_000), [hoshimov], [novel]),
    ]
    books[0].add_edition(PdfEdition(page_count=420))
    books[0].add_edition(AudioEdition(duration=timedelta(hours=14)))
    books[2].add_edition(EpubEdition(word_count=95_000))
    books[4].add_edition(PdfEdition(page_count=120))
    books[7].add_edition(EpubEdition(word_count=160_000))
    return books
