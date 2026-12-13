from datetime import timedelta
from decimal import Decimal

from bookhub.domain.accounts.models import Role, User, Wallet
from bookhub.domain.catalog.editions import (
    AudioEdition,
    BookEdition,
    EditionFormat,
    EpubEdition,
    PdfEdition,
)
from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.payments.receipts import PaymentMethodType, PaymentReceipt
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.models import (
    AuthorRecord,
    BookEditionRecord,
    BookRecord,
    GenreRecord,
    OrderItemRecord,
    OrderRecord,
    UserRecord,
)

MINOR_UNITS = 100


class CorruptedRecordError(Exception):
    pass


def to_minor_units(money: Money) -> int:
    return int(money.amount * MINOR_UNITS)


def from_minor_units(minor: int, currency: str) -> Money:
    return Money(Decimal(minor) / MINOR_UNITS, currency)


def author_to_domain(record: AuthorRecord) -> Author:
    return Author(full_name=record.full_name, id=record.id)


def genre_to_domain(record: GenreRecord) -> Genre:
    return Genre(name=record.name, id=record.id)


def edition_to_domain(record: BookEditionRecord) -> BookEdition:
    match EditionFormat(record.format):
        case EditionFormat.PDF:
            return PdfEdition(page_count=_required(record.page_count, "page_count"))
        case EditionFormat.EPUB:
            return EpubEdition(word_count=_required(record.word_count, "word_count"))
        case EditionFormat.AUDIO:
            return AudioEdition(
                duration=timedelta(seconds=_required(record.duration_seconds, "duration_seconds")),
                bitrate_kbps=_required(record.bitrate_kbps, "bitrate_kbps"),
            )


def edition_to_record(edition: BookEdition) -> BookEditionRecord:
    record = BookEditionRecord(format=edition.format.value)
    match edition:
        case PdfEdition():
            record.page_count = edition.page_count
        case EpubEdition():
            record.word_count = edition.word_count
        case AudioEdition():
            record.duration_seconds = int(edition.duration.total_seconds())
            record.bitrate_kbps = edition.bitrate_kbps
    return record


def book_to_domain(record: BookRecord) -> Book:
    book = Book(
        title=record.title,
        price=from_minor_units(record.price_minor, record.currency),
        authors=[author_to_domain(author) for author in record.authors],
        genres=[genre_to_domain(genre) for genre in record.genres],
        description=record.description,
        published_year=record.published_year,
        isbn=record.isbn,
        id=record.id,
    )
    for edition in record.editions:
        book.add_edition(edition_to_domain(edition))
    return book


def book_to_record(
    book: Book, authors: list[AuthorRecord], genres: list[GenreRecord]
) -> BookRecord:
    return BookRecord(
        id=book.id,
        title=book.title,
        isbn=book.isbn,
        description=book.description,
        published_year=book.published_year,
        price_minor=to_minor_units(book.price),
        currency=book.price.currency,
        authors=authors,
        genres=genres,
        editions=[edition_to_record(edition) for edition in book.editions],
    )


def user_to_domain(record: UserRecord) -> User:
    return User(
        email=record.email,
        full_name=record.full_name,
        role=Role(record.role),
        wallet=Wallet(from_minor_units(record.wallet_balance_minor, record.currency)),
        password_hash=record.password_hash,
        id=record.id,
    )


def copy_user_to_record(user: User, record: UserRecord) -> None:
    record.email = user.email
    record.full_name = user.full_name
    record.role = user.role.value
    record.password_hash = user.password_hash
    record.wallet_balance_minor = to_minor_units(user.wallet.balance)
    record.currency = user.wallet.balance.currency


def order_from_purchase(purchase: Purchase) -> OrderRecord:
    receipt = purchase.receipt
    return OrderRecord(
        id=receipt.transaction_id,
        user_id=purchase.user_id,
        payment_method=receipt.method.value,
        reference=receipt.reference,
        amount_minor=to_minor_units(receipt.amount),
        currency=receipt.amount.currency,
        paid_at=receipt.paid_at,
    )


def order_item_to_record(purchase: Purchase) -> OrderItemRecord:
    return OrderItemRecord(
        id=purchase.id,
        book_id=purchase.book_id,
        price_minor=to_minor_units(purchase.price),
        currency=purchase.price.currency,
        expires_at=purchase.expires_at,
    )


def purchase_to_domain(record: OrderItemRecord) -> Purchase:
    order = record.order
    receipt = PaymentReceipt(
        method=PaymentMethodType(order.payment_method),
        amount=from_minor_units(order.amount_minor, order.currency),
        reference=order.reference,
        paid_at=order.paid_at,
        transaction_id=order.id,
    )
    return Purchase(
        user_id=order.user_id,
        book_id=record.book_id,
        price=from_minor_units(record.price_minor, record.currency),
        receipt=receipt,
        expires_at=record.expires_at,
        id=record.id,
    )


def _required(value: int | None, column: str) -> int:
    if value is None:
        raise CorruptedRecordError(f"Edition column '{column}' is empty")
    return value
