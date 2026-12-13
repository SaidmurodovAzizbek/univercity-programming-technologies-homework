from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Column, ForeignKey, Index, String, Table, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from bookhub.infrastructure.persistence.database import Base
from bookhub.infrastructure.persistence.types import UtcDateTime

book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("book_id", ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("author_id", ForeignKey("authors.id", ondelete="RESTRICT"), primary_key=True),
)

book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="RESTRICT"), primary_key=True),
)


class AuthorRecord(Base):
    __tablename__ = "authors"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))


class GenreRecord(Base):
    __tablename__ = "genres"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class BookRecord(Base):
    __tablename__ = "books"
    __table_args__ = (
        Index("ix_books_isbn", "isbn", unique=True),
        Index("ix_books_title", "title"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    isbn: Mapped[str | None] = mapped_column(String(13))
    description: Mapped[str] = mapped_column(Text)
    published_year: Mapped[int | None]
    price_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3))

    authors: Mapped[list[AuthorRecord]] = relationship(secondary=book_authors)
    genres: Mapped[list[GenreRecord]] = relationship(secondary=book_genres)
    editions: Mapped[list[BookEditionRecord]] = relationship(
        back_populates="book", cascade="all, delete-orphan"
    )


class BookEditionRecord(Base):
    __tablename__ = "book_editions"
    __table_args__ = (UniqueConstraint("book_id", "format"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    book_id: Mapped[UUID] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    format: Mapped[str] = mapped_column(String(10))
    page_count: Mapped[int | None]
    word_count: Mapped[int | None]
    duration_seconds: Mapped[int | None]
    bitrate_kbps: Mapped[int | None]

    book: Mapped[BookRecord] = relationship(back_populates="editions")


class UserRecord(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20))
    password_hash: Mapped[str | None] = mapped_column(String(255))
    wallet_balance_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3))


class OrderRecord(Base):
    __tablename__ = "orders"
    __table_args__ = (Index("ix_orders_user_id_paid_at", "user_id", "paid_at"),)

    id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    payment_method: Mapped[str] = mapped_column(String(20))
    reference: Mapped[str] = mapped_column(String(100))
    amount_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3))
    paid_at: Mapped[datetime] = mapped_column(UtcDateTime())

    items: Mapped[list[OrderItemRecord]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )


class OrderItemRecord(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        Index("ix_order_items_order_id", "order_id"),
        Index("ix_order_items_book_id", "book_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    order_id: Mapped[UUID] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    book_id: Mapped[UUID] = mapped_column(ForeignKey("books.id", ondelete="RESTRICT"))
    price_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3))
    expires_at: Mapped[datetime | None] = mapped_column(UtcDateTime())

    order: Mapped[OrderRecord] = relationship(back_populates="items")
