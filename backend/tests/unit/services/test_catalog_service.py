from uuid import uuid4

import pytest

from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryBookRepository
from bookhub.services.catalog_service import CatalogService


@pytest.fixture
def service() -> CatalogService:
    return CatalogService(InMemoryBookRepository())


def test_added_book_can_be_retrieved(service: CatalogService) -> None:
    book = service.add_book(
        Book(title="Ruhlar isyoni", price=Money.of(20_000), authors=[Author("Erkin Vohidov")])
    )

    assert service.get_book(book.id) is book
    assert service.list_books() == [book]


def test_free_books_and_author_filters(service: CatalogService) -> None:
    vohidov = Author("Erkin Vohidov")
    qodiriy = Author("Abdulla Qodiriy")
    paid = service.add_book(Book(title="Nido", price=Money.of(15_000), authors=[vohidov]))
    free = service.add_book(Book(title="Obid ketmon", price=Money.zero(), authors=[qodiriy]))

    assert service.list_free_books() == [free]
    assert service.list_books_by_author(vohidov) == [paid]


def test_missing_book_raises_error(service: CatalogService) -> None:
    with pytest.raises(BookNotFoundError):
        service.get_book(uuid4())
