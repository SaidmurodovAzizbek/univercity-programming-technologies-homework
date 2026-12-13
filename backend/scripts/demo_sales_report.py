from datetime import UTC, date, datetime

from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.pricing.discounts import DiscountCalculator
from bookhub.domain.reports.sales import SalesReportBuilder
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer
from bookhub.infrastructure.notifications.in_memory import InMemoryNotifier
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)
from bookhub.services.account_service import AccountService
from bookhub.services.checkout_service import CheckoutService


def main() -> None:
    books = InMemoryBookRepository()
    users = InMemoryUserRepository()
    purchases = InMemoryPurchaseRepository()
    checkout = CheckoutService(
        books=books,
        users=users,
        purchases=purchases,
        discounts=DiscountCalculator([]),
        invoice_renderer=PlainTextInvoiceRenderer(),
        notifier=InMemoryNotifier(),
    )
    accounts = AccountService(users)

    author = Author("Erkin Vohidov")
    catalog = [
        Book(title=title, price=Money.of(price), authors=[author])
        for title, price in [("Nido", 20_000), ("Oltin devor", 25_000), ("Ruhlar isyoni", 30_000)]
    ]
    for book in catalog:
        books.add(book)

    for index, owned_titles in enumerate([3, 2, 1], start=1):
        reader = accounts.register(f"reader{index}@bookhub.uz", f"O'quvchi {index}")
        accounts.top_up_wallet(reader.id, Money.of(100_000))
        cart = [book.id for book in catalog[:owned_titles]]
        checkout.checkout(reader.id, cart, WalletPayment(reader.wallet))

    today = datetime.now(UTC).date()
    report = (
        SalesReportBuilder("Oylik savdo hisoboti")
        .for_period(date(today.year, today.month, 1), today)
        .with_purchases(purchases.list_all())
        .with_book_titles({book.id: book.title for book in catalog})
        .top(3)
        .prepared_by("BookHub admin")
        .build(datetime.now(UTC))
    )

    print(f"{report.title} ({report.period_start} — {report.period_end})")
    print(f"Xaridlar: {report.purchase_count}, mijozlar: {report.unique_customers}")
    print(f"Tushum: {report.total_revenue}")
    for position, book in enumerate(report.top_books, start=1):
        print(f"  {position}. {book.title}: {book.copies_sold} nusxa, {book.revenue}")


if __name__ == "__main__":
    main()
