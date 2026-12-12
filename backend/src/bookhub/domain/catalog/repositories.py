from typing import Protocol
from uuid import UUID

from bookhub.domain.catalog.models import Book


class BookRepository(Protocol):
    def add(self, book: Book) -> None: ...

    def get(self, book_id: UUID) -> Book | None: ...

    def list_all(self) -> list[Book]: ...
