from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.payments.methods import WalletPayment
from bookhub.domain.pricing.discounts import DiscountCalculator, default_discount_policies
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer
from bookhub.infrastructure.notifications.console import ConsoleNotifier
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
    checkout = CheckoutService(
        books=books,
        users=users,
        purchases=InMemoryPurchaseRepository(),
        discounts=DiscountCalculator(default_discount_policies()),
        invoice_renderer=PlainTextInvoiceRenderer(),
        notifier=ConsoleNotifier(),
    )

    author = Author("Erkin Vohidov")
    cart = []
    for title, price in [("Ruhlar isyoni", 30_000), ("Oltin devor", 25_000), ("Nido", 20_000)]:
        book = Book(title=title, price=Money.of(price), authors=[author])
        books.add(book)
        cart.append(book.id)

    accounts = AccountService(users)
    reader = accounts.register("reader@bookhub.uz", "Ali Valiyev")
    accounts.top_up_wallet(reader.id, Money.of(100_000))

    result = checkout.checkout(reader.id, cart, WalletPayment(reader.wallet))

    print(f"\nTo'landi: {result.receipt.amount}, hamyon qoldig'i: {reader.wallet.balance}")


if __name__ == "__main__":
    main()
