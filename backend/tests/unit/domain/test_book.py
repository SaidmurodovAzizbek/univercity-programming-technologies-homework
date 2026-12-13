import pytest

from bookhub.domain.catalog.editions import EditionFormat, EpubEdition, PdfEdition
from bookhub.domain.catalog.errors import DuplicateEditionError, InvalidBookError
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.shared.money import Money


@pytest.fixture
def author() -> Author:
    return Author("Abdulla Qodiriy")


def test_book_without_price_is_free(author: Author) -> None:
    assert Book(title="Mehrobdan chayon", price=Money.zero(), authors=[author]).is_free


def test_book_with_price_is_paid(author: Author) -> None:
    assert not Book(title="O'tkan kunlar", price=Money.of(30_000), authors=[author]).is_free


def test_book_requires_title_and_author(author: Author) -> None:
    with pytest.raises(InvalidBookError):
        Book(title=" ", price=Money.zero(), authors=[author])
    with pytest.raises(InvalidBookError):
        Book(title="Nomsiz", price=Money.zero(), authors=[])


def test_editions_are_added_once_per_format(author: Author) -> None:
    book = Book(title="O'tkan kunlar", price=Money.of(30_000), authors=[author])

    book.add_edition(PdfEdition(page_count=400))
    book.add_edition(EpubEdition(word_count=90_000))

    assert book.available_formats == (EditionFormat.PDF, EditionFormat.EPUB)
    with pytest.raises(DuplicateEditionError):
        book.add_edition(PdfEdition(page_count=410))


def test_entities_are_equal_by_identity(author: Author) -> None:
    same_author = Author("Boshqa ism", id=author.id)

    assert author == same_author
    assert author != Author("Abdulla Qodiriy")


def test_isbn_is_normalized_to_digits() -> None:
    book = Book(
        title="O'tkan kunlar",
        price=Money.of(1),
        authors=[Author("Abdulla Qodiriy")],
        isbn="978-9943 01001-1",
    )

    assert book.isbn == "9789943010011"


@pytest.mark.parametrize("isbn", ["12345", "978-ABC-0000-00", "12345678901234"])
def test_invalid_isbn_is_rejected(isbn: str) -> None:
    with pytest.raises(InvalidBookError):
        Book(title="X", price=Money.of(1), authors=[Author("Y")], isbn=isbn)
