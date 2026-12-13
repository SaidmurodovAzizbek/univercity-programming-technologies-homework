from datetime import timedelta

import fakeredis

from bookhub.domain.catalog.editions import PdfEdition
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.cache.redis_cache import RedisCache
from bookhub.infrastructure.repositories.in_memory import InMemoryBookRepository
from bookhub.services.catalog_cache import CachedCatalog


class CountingBookRepository(InMemoryBookRepository):
    def __init__(self) -> None:
        super().__init__()
        self.list_calls = 0

    def list_all(self) -> list[Book]:
        self.list_calls += 1
        return super().list_all()


def make_catalog() -> tuple[CachedCatalog, CountingBookRepository]:
    books = CountingBookRepository()
    book = Book(title="Nido", price=Money.zero(), authors=[Author("Erkin Vohidov")])
    book.add_edition(PdfEdition(page_count=120))
    books.add(book)
    cache = RedisCache(fakeredis.FakeRedis(decode_responses=True))
    return CachedCatalog(books, cache, ttl=timedelta(minutes=5)), books


def test_second_read_is_served_from_cache() -> None:
    catalog, books = make_catalog()

    first = catalog.list_summaries()
    second = catalog.list_summaries()

    assert first == second
    assert second[0].title == "Nido"
    assert second[0].formats == ["pdf"]
    assert books.list_calls == 1


def test_adding_book_invalidates_cache() -> None:
    catalog, books = make_catalog()
    catalog.list_summaries()

    catalog.add_book(Book(title="Ruhlar isyoni", price=Money.of(1), authors=[Author("E")]))

    assert len(catalog.list_summaries()) == 2
    assert books.list_calls == 2
