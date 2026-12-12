from datetime import date

from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.payments.errors import PaymentError
from bookhub.domain.payments.methods import (
    CardPayment,
    GiftCardPayment,
    PaymentMethod,
    WalletPayment,
)
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)
from bookhub.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from bookhub.services.account_service import AccountService
from bookhub.services.catalog_service import CatalogService
from bookhub.services.purchase_service import PurchaseService


def main() -> None:
    books = InMemoryBookRepository()
    users = InMemoryUserRepository()
    catalog = CatalogService(books)
    accounts = AccountService(users, Argon2PasswordHasher())
    purchases = PurchaseService(books, users, InMemoryPurchaseRepository())

    author = Author("Erkin Vohidov")
    titles_and_prices = [("Ruhlar isyoni", 30_000), ("Oltin devor", 25_000), ("Nido", 20_000)]
    paid_books = [
        catalog.add_book(Book(title=title, price=Money.of(price), authors=[author]))
        for title, price in titles_and_prices
    ]

    reader = accounts.register("reader@bookhub.uz", "Ali Valiyev", "Kitobxon2026")
    accounts.top_up_wallet(reader.id, Money.of(50_000))

    payment_methods: list[PaymentMethod] = [
        CardPayment("4111 1111 1111 1111", "Ali Valiyev", date(2030, 12, 31)),
        WalletPayment(reader.wallet),
        GiftCardPayment("BOOKHUB2026", Money.of(10_000)),
    ]

    for book, payment_method in zip(paid_books, payment_methods, strict=True):
        try:
            purchase = purchases.purchase_book(reader.id, book.id, payment_method)
            receipt = purchase.receipt
            print(f"✔ {book.title}: {receipt.amount} [{receipt.method}] {receipt.reference}")
        except PaymentError as error:
            print(f"✘ {book.title}: {error}")

    owned = [book.title for book in purchases.list_owned_books(reader.id)]
    print(f"Sotib olingan kitoblar: {', '.join(owned)}")
    print(f"Hamyon qoldig'i: {reader.wallet.balance}")


if __name__ == "__main__":
    main()
