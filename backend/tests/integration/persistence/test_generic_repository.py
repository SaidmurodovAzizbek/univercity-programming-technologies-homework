from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.shared.errors import EntityNotFoundError
from bookhub.domain.shared.money import Money
from bookhub.domain.shared.repository import Repository
from bookhub.infrastructure.persistence.repositories import (
    SqlAlchemyAuthorRepository,
    SqlAlchemyBookRepository,
    SqlAlchemyGenreRepository,
)


@pytest.fixture
def authors(session: Session) -> Repository[Author]:
    return SqlAlchemyAuthorRepository(session)


def test_create_and_get_by_id(authors: Repository[Author], session: Session) -> None:
    author = authors.create(Author("Abdulla Qodiriy"))
    session.commit()
    session.expunge_all()

    loaded = authors.get_by_id(author.id)

    assert loaded == author
    assert loaded.full_name == "Abdulla Qodiriy"


def test_get_all_returns_every_entity(authors: Repository[Author]) -> None:
    for name in ("Cho'lpon", "Erkin Vohidov", "Abdulla Oripov"):
        authors.create(Author(name))

    assert sorted(author.full_name for author in authors.get_all()) == [
        "Abdulla Oripov",
        "Cho'lpon",
        "Erkin Vohidov",
    ]


def test_update_changes_stored_entity(authors: Repository[Author], session: Session) -> None:
    author = authors.create(Author("Qodiriy"))

    author.full_name = "Abdulla Qodiriy"
    authors.update(author)
    session.expunge_all()

    assert authors.get_by_id(author.id).full_name == "Abdulla Qodiriy"


def test_delete_removes_entity(authors: Repository[Author]) -> None:
    author = authors.create(Author("Vaqtincha muallif"))

    authors.delete(author.id)

    assert authors.get_by_id(author.id) is None


@pytest.mark.parametrize("operation", ["update", "delete"])
def test_missing_entity_raises_not_found(authors: Repository[Author], operation: str) -> None:
    with pytest.raises(EntityNotFoundError, match="Author"):
        if operation == "update":
            authors.update(Author("Yo'q", id=uuid4()))
        else:
            authors.delete(uuid4())


def test_genre_name_must_be_unique(session: Session) -> None:
    genres = SqlAlchemyGenreRepository(session)
    genres.create(Genre("Roman"))

    with pytest.raises(IntegrityError):
        genres.create(Genre("Roman"))


def test_author_with_books_cannot_be_deleted(authors: Repository[Author], session: Session) -> None:
    author = Author("Cho'lpon")
    SqlAlchemyBookRepository(session).add(
        Book(title="Kecha va kunduz", price=Money.of(1), authors=[author])
    )

    with pytest.raises(IntegrityError):
        authors.delete(author.id)
