from datetime import timedelta

from bookhub.domain.catalog.editions import AudioEdition, EpubEdition, PdfEdition
from bookhub.domain.catalog.models import Author, Book, Genre
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryBookRepository
from bookhub.services.catalog_service import CatalogService


def main() -> None:
    catalog = CatalogService(InMemoryBookRepository())
    qodiriy = Author("Abdulla Qodiriy")
    novel = Genre("Roman")

    past_days = Book(
        title="O'tkan kunlar",
        price=Money.of(35_000),
        authors=[qodiriy],
        genres=[novel],
        published_year=1926,
    )
    past_days.add_edition(PdfEdition(page_count=420))
    past_days.add_edition(EpubEdition(word_count=96_000))
    past_days.add_edition(AudioEdition(duration=timedelta(hours=14, minutes=10)))

    scorpion = Book(
        title="Mehrobdan chayon",
        price=Money.zero(),
        authors=[qodiriy],
        genres=[novel],
        published_year=1929,
    )
    scorpion.add_edition(PdfEdition(page_count=310))

    catalog.add_book(past_days)
    catalog.add_book(scorpion)

    print("Katalog:")
    for book in catalog.list_books():
        price = "bepul" if book.is_free else str(book.price)
        print(f"  {book.title} ({book.published_year}) - {price}")
        for edition in book.editions:
            print(f"    {edition.summary()}")

    free_titles = [book.title for book in catalog.list_free_books()]
    print(f"Bepul kitoblar: {', '.join(free_titles)}")


if __name__ == "__main__":
    main()
