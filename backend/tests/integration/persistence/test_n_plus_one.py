import pytest
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.models import BookRecord
from bookhub.infrastructure.persistence.query_counter import QueryCounter
from bookhub.infrastructure.persistence.repositories import SqlAlchemyBookRepository


def add_books(session: Session, count: int) -> None:
    books = SqlAlchemyBookRepository(session)
    for index in range(count):
        books.add(
            Book(
                title=f"Kitob {index}",
                price=Money.of(10_000),
                authors=[Author(f"Muallif {index}")],
                genres=[Genre(f"Janr {index}")],
            )
        )
    session.commit()
    session.expunge_all()


@pytest.mark.parametrize("book_count", [5, 20])
def test_lazy_loading_causes_n_plus_one_queries(
    engine: Engine, session: Session, book_count: int
) -> None:
    add_books(session, book_count)

    with QueryCounter(engine) as counter:
        for record in session.scalars(select(BookRecord)):
            _ = [author.full_name for author in record.authors]

    assert counter.count == 1 + book_count


@pytest.mark.parametrize("book_count", [5, 20])
def test_selectinload_keeps_query_count_constant(
    engine: Engine, session: Session, book_count: int
) -> None:
    add_books(session, book_count)

    with QueryCounter(engine) as counter:
        books = SqlAlchemyBookRepository(session).list_all()

    assert len(books) == book_count
    assert counter.count == 4
