from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import timedelta
from uuid import UUID

from bookhub.domain.catalog.models import Book
from bookhub.domain.catalog.repositories import BookRepository
from bookhub.services.cache import Cache

CATALOG_KEY = "catalog:summaries"


@dataclass(frozen=True, slots=True)
class BookSummary:
    id: str
    title: str
    authors: list[str]
    price: str
    formats: list[str]

    @classmethod
    def from_book(cls, book: Book) -> BookSummary:
        return cls(
            id=str(book.id),
            title=book.title,
            authors=[author.full_name for author in book.authors],
            price=str(book.price),
            formats=[edition_format.value for edition_format in book.available_formats],
        )


class CachedCatalog:
    def __init__(
        self, books: BookRepository, cache: Cache, ttl: timedelta = timedelta(minutes=5)
    ) -> None:
        self._books = books
        self._cache = cache
        self._ttl = ttl

    def list_summaries(self) -> list[BookSummary]:
        cached = self._cache.get(CATALOG_KEY)
        if cached is not None:
            return [BookSummary(**item) for item in json.loads(cached)]
        summaries = [BookSummary.from_book(book) for book in self._books.list_all()]
        payload = json.dumps([asdict(summary) for summary in summaries], ensure_ascii=False)
        self._cache.set(CATALOG_KEY, payload, self._ttl)
        return summaries

    def add_book(self, book: Book) -> UUID:
        self._books.add(book)
        self.invalidate()
        return book.id

    def invalidate(self) -> None:
        self._cache.delete(CATALOG_KEY)
