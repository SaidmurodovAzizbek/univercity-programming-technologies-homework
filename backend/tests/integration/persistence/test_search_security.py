from uuid import uuid4

import pytest
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.models import UserRecord
from bookhub.infrastructure.persistence.repositories import SqlAlchemyBookRepository, escape_like

TITLES = ["O'tkan kunlar", "Kecha va kunduz", "100% she'riyat", "Nido_2"]


@pytest.fixture
def books(session: Session) -> SqlAlchemyBookRepository:
    repository = SqlAlchemyBookRepository(session)
    for title in TITLES:
        repository.add(Book(title=title, price=Money.of(1), authors=[Author("Muallif")]))
    session.add(
        UserRecord(
            email="admin@bookhub.uz",
            full_name="Admin",
            role="admin",
            wallet_balance_minor=0,
            currency="UZS",
            id=uuid4(),
        )
    )
    session.commit()
    return repository


def test_search_is_case_insensitive(books: SqlAlchemyBookRepository) -> None:
    assert [book.title for book in books.search_by_title("KUN")] == [
        "Kecha va kunduz",
        "O'tkan kunlar",
    ]


def test_apostrophe_in_query_is_treated_as_text(books: SqlAlchemyBookRepository) -> None:
    assert [book.title for book in books.search_by_title("O'tkan")] == ["O'tkan kunlar"]


@pytest.mark.parametrize(
    "payload",
    [
        "zzz' OR '1'='1' --",
        "zzz' UNION SELECT id, email, NULL, role, NULL, 0, currency FROM users --",
        "zzz'; DROP TABLE books; --",
    ],
    ids=["tautology", "union", "stacked-query"],
)
def test_injection_payloads_match_nothing(
    books: SqlAlchemyBookRepository, session: Session, payload: str
) -> None:
    assert books.search_by_title(payload) == []
    assert "books" in inspect(session.get_bind()).get_table_names()


@pytest.mark.parametrize(("query", "expected"), [("%", ["100% she'riyat"]), ("_", ["Nido_2"])])
def test_like_wildcards_are_escaped(
    books: SqlAlchemyBookRepository, query: str, expected: list[str]
) -> None:
    assert [book.title for book in books.search_by_title(query)] == expected


def test_escape_like_escapes_backslash_first() -> None:
    assert escape_like("a\\b%c_") == "a\\\\b\\%c\\_"
