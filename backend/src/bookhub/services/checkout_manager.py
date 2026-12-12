import smtplib
from datetime import date
from email.message import EmailMessage
from uuid import UUID

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.invoices.models import Invoice
from bookhub.domain.invoices.renderer import InvoiceRenderer
from bookhub.domain.payments.methods import CardPayment, GiftCardPayment, WalletPayment
from bookhub.domain.pricing.discounts import (
    DiscountCalculator,
    DiscountContext,
    default_discount_policies,
)
from bookhub.domain.purchases.eligibility import ensure_book_is_purchasable
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer
from bookhub.infrastructure.repositories.in_memory import (
    InMemoryBookRepository,
    InMemoryPurchaseRepository,
    InMemoryUserRepository,
)


class CheckoutManager:
    def __init__(
        self,
        books: InMemoryBookRepository,
        users: InMemoryUserRepository,
        purchases: InMemoryPurchaseRepository,
        smtp_host: str = "localhost",
        smtp_port: int = 25,
        discounts: DiscountCalculator | None = None,
        invoice_renderer: InvoiceRenderer | None = None,
    ) -> None:
        self.invoice_renderer = invoice_renderer or PlainTextInvoiceRenderer()
        self.books = books
        self.discounts = discounts or DiscountCalculator(default_discount_policies())
        self.users = users
        self.purchases = purchases
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port

    def checkout(
        self,
        user_id: UUID,
        book_ids: list[UUID],
        payment_type: str,
        payment_details: dict[str, str],
        promo_code: str | None = None,
        send_email: bool = True,
    ) -> str:
        user = self.users.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)

        books = []
        for book_id in book_ids:
            book = self.books.get(book_id)
            if book is None:
                raise BookNotFoundError(book_id)
            ensure_book_is_purchasable(book, user_id, self.purchases)
            books.append(book)

        subtotal = sum((book.price for book in books), Money.zero())
        applied_discount = self.discounts.calculate(
            DiscountContext(
                subtotal=subtotal,
                item_count=len(books),
                previous_purchase_count=len(self.purchases.list_by_user(user_id)),
                promo_code=promo_code,
            )
        )
        invoice = Invoice.issue(user, books, applied_discount)

        if payment_type == "card":
            method = CardPayment(
                payment_details["number"],
                payment_details["holder"],
                date.fromisoformat(payment_details["expires_on"]),
            )
        elif payment_type == "wallet":
            method = WalletPayment(user.wallet)
        elif payment_type == "gift_card":
            method = GiftCardPayment(payment_details["code"], Money.of(payment_details["balance"]))
        else:
            raise ValueError(f"Unknown payment type: {payment_type}")
        receipt = method.pay(invoice.total)

        for book in books:
            self.purchases.add(
                Purchase(user_id=user_id, book_id=book.id, price=book.price, receipt=receipt)
            )

        invoice_text = self.invoice_renderer.render(invoice)

        if send_email:
            message = EmailMessage()
            message["From"] = "no-reply@bookhub.uz"
            message["To"] = user.email
            message["Subject"] = f"BookHub invoice {invoice.number}"
            message.set_content(invoice_text)
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
                smtp.send_message(message)

        return invoice_text
