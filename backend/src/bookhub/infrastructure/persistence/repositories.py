from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, exists, or_, select
from sqlalchemy.orm import Session, contains_eager, selectinload

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.purchases.models import Purchase
from bookhub.infrastructure.persistence.generic import SqlAlchemyRepository
from bookhub.infrastructure.persistence.mappers import (
    book_to_domain,
    book_to_record,
    order_from_purchase,
    order_item_to_record,
    purchase_to_domain,
    user_to_domain,
)
from bookhub.infrastructure.persistence.models import (
    AuthorRecord,
    BookRecord,
    GenreRecord,
    OrderItemRecord,
    OrderRecord,
    UserRecord,
)
from bookhub.infrastructure.persistence.record_mappers import (
    AuthorMapper,
    GenreMapper,
    UserMapper,
)

LIKE_ESCAPE = "\\"

BOOK_LOADING_OPTIONS = (
    selectinload(BookRecord.authors),
    selectinload(BookRecord.genres),
    selectinload(BookRecord.editions),
)


def escape_like(value: str) -> str:
    return (
        value.replace(LIKE_ESCAPE, LIKE_ESCAPE * 2)
        .replace("%", f"{LIKE_ESCAPE}%")
        .replace("_", f"{LIKE_ESCAPE}_")
    )


class SqlAlchemyBookRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, book: Book) -> None:
        authors = [self._author_record(author) for author in book.authors]
        genres = [self._genre_record(genre) for genre in book.genres]
        self._session.add(book_to_record(book, authors, genres))
        self._session.flush()

    def get(self, book_id: UUID) -> Book | None:
        record = self._session.get(BookRecord, book_id, options=BOOK_LOADING_OPTIONS)
        return book_to_domain(record) if record else None

    def list_all(self) -> list[Book]:
        statement = select(BookRecord).options(*BOOK_LOADING_OPTIONS).order_by(BookRecord.title)
        return [book_to_domain(record) for record in self._session.scalars(statement)]

    def search_by_title(self, query: str) -> list[Book]:
        pattern = f"%{escape_like(query.strip())}%"
        statement = (
            select(BookRecord)
            .options(*BOOK_LOADING_OPTIONS)
            .where(BookRecord.title.ilike(pattern, escape=LIKE_ESCAPE))
            .order_by(BookRecord.title)
        )
        return [book_to_domain(record) for record in self._session.scalars(statement)]

    def _author_record(self, author: Author) -> AuthorRecord:
        return self._session.get(AuthorRecord, author.id) or AuthorRecord(
            id=author.id, full_name=author.full_name
        )

    def _genre_record(self, genre: Genre) -> GenreRecord:
        return self._session.get(GenreRecord, genre.id) or GenreRecord(id=genre.id, name=genre.name)


class SqlAlchemyAuthorRepository(SqlAlchemyRepository[Author, AuthorRecord]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, AuthorRecord, AuthorMapper())


class SqlAlchemyGenreRepository(SqlAlchemyRepository[Genre, GenreRecord]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, GenreRecord, GenreMapper())


class SqlAlchemyUserRepository(SqlAlchemyRepository[User, UserRecord]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, UserRecord, UserMapper())

    def add(self, user: User) -> None:
        self.create(user)

    def save(self, user: User) -> None:
        if self._session.get(UserRecord, user.id) is None:
            self.create(user)
        else:
            self.update(user)

    def get(self, user_id: UUID) -> User | None:
        return self.get_by_id(user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(UserRecord).where(UserRecord.email == email.strip().lower())
        record = self._session.scalars(statement).one_or_none()
        return user_to_domain(record) if record else None


class SqlAlchemyPurchaseRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, purchase: Purchase) -> None:
        order = self._session.get(OrderRecord, purchase.receipt.transaction_id)
        if order is None:
            order = order_from_purchase(purchase)
            self._session.add(order)
        order.items.append(order_item_to_record(purchase))
        self._session.flush()

    def list_by_user(self, user_id: UUID) -> list[Purchase]:
        statement = self._items_with_orders().where(OrderRecord.user_id == user_id)
        return [purchase_to_domain(record) for record in self._session.scalars(statement)]

    def list_all(self) -> list[Purchase]:
        records = self._session.scalars(self._items_with_orders())
        return [purchase_to_domain(record) for record in records]

    def has_active_access(self, user_id: UUID, book_id: UUID, at: datetime) -> bool:
        condition = exists().where(
            OrderItemRecord.order_id == OrderRecord.id,
            OrderRecord.user_id == user_id,
            OrderItemRecord.book_id == book_id,
            or_(OrderItemRecord.expires_at.is_(None), OrderItemRecord.expires_at > at),
        )
        return bool(self._session.scalar(select(condition)))

    @staticmethod
    def _items_with_orders() -> Select[tuple[OrderItemRecord]]:
        return (
            select(OrderItemRecord)
            .join(OrderItemRecord.order)
            .options(contains_eager(OrderItemRecord.order))
            .order_by(OrderRecord.paid_at, OrderItemRecord.id)
        )
