from uuid import UUID

from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.catalog.repositories import BookRepository


class CatalogService:
    def __init__(self, books: BookRepository) -> None:
        self._books = books

    def add_book(self, book: Book) -> Book:
        self._books.add(book)
        return book

    def get_book(self, book_id: UUID) -> Book:
        book = self._books.get(book_id)
        if book is None:
            raise BookNotFoundError(book_id)
        return book

    def list_books(self) -> list[Book]:
        return self._books.list_all()

    def search_books(self, query: str) -> list[Book]:
        return self._books.search_by_title(query)

    def list_free_books(self) -> list[Book]:
        return [book for book in self._books.list_all() if book.is_free]

    def list_books_by_author(self, author: Author) -> list[Book]:
        return [book for book in self._books.list_all() if book.is_written_by(author)]
