from dataclasses import dataclass, field
from uuid import UUID, uuid4

from bookhub.domain.catalog.editions import BookEdition, EditionFormat
from bookhub.domain.catalog.errors import DuplicateEditionError, InvalidBookError
from bookhub.domain.shared.entity import Entity
from bookhub.domain.shared.money import Money


@dataclass(eq=False)
class Author(Entity):
    full_name: str
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not self.full_name.strip():
            raise InvalidBookError("Author name cannot be empty")


@dataclass(eq=False)
class Genre(Entity):
    name: str
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidBookError("Genre name cannot be empty")


@dataclass(eq=False)
class Book(Entity):
    title: str
    price: Money
    authors: list[Author]
    genres: list[Genre] = field(default_factory=list)
    description: str = ""
    published_year: int | None = None
    isbn: str | None = None
    id: UUID = field(default_factory=uuid4)
    _editions: dict[EditionFormat, BookEdition] = field(
        default_factory=dict, init=False, repr=False
    )

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise InvalidBookError("Book title cannot be empty")
        if not self.authors:
            raise InvalidBookError("Book must have at least one author")
        if self.isbn is not None:
            self.isbn = self._normalize_isbn(self.isbn)

    @property
    def is_free(self) -> bool:
        return self.price.is_zero

    @property
    def editions(self) -> tuple[BookEdition, ...]:
        return tuple(self._editions.values())

    @property
    def available_formats(self) -> tuple[EditionFormat, ...]:
        return tuple(self._editions)

    def add_edition(self, edition: BookEdition) -> None:
        if edition.format in self._editions:
            raise DuplicateEditionError(f"'{self.title}' already has a {edition.format} edition")
        self._editions[edition.format] = edition

    def change_price(self, new_price: Money) -> None:
        self.price = new_price

    def is_written_by(self, author: Author) -> bool:
        return author in self.authors

    @staticmethod
    def _normalize_isbn(isbn: str) -> str:
        digits = isbn.replace("-", "").replace(" ", "")
        if not digits.isdigit() or len(digits) not in (10, 13):
            raise InvalidBookError(f"ISBN must contain 10 or 13 digits, got '{isbn}'")
        return digits
