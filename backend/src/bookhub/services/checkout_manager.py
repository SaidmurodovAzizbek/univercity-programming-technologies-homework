import smtplib
from datetime import UTC, date, datetime
from decimal import Decimal
from email.message import EmailMessage
from uuid import UUID, uuid4

from bookhub.domain.accounts.errors import UserNotFoundError
from bookhub.domain.catalog.errors import BookNotFoundError
from bookhub.domain.payments.methods import CardPayment, GiftCardPayment, WalletPayment
from bookhub.domain.purchases.errors import BookAlreadyOwnedError, FreeBookPurchaseError
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.money import Money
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
    ) -> None:
        self.books = books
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
            if book.is_free:
                raise FreeBookPurchaseError(book_id)
            if self.purchases.exists(user_id, book_id):
                raise BookAlreadyOwnedError(user_id, book_id)
            books.append(book)

        subtotal = Money.zero()
        for book in books:
            subtotal = subtotal + book.price

        discount = Money.zero()
        discount_name = None
        if promo_code == "BOOKHUB10":
            discount = subtotal * Decimal("0.10")
            discount_name = "Promo code BOOKHUB10"
        elif promo_code == "READER20":
            discount = subtotal * Decimal("0.20")
            discount_name = "Promo code READER20"
        elif len(books) >= 3:
            discount = subtotal * Decimal("0.15")
            discount_name = "Bulk purchase"
        elif not self.purchases.list_by_user(user_id):
            discount = subtotal * Decimal("0.05")
            discount_name = "First purchase"
        total = subtotal - discount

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
        receipt = method.pay(total)

        for book in books:
            self.purchases.add(
                Purchase(user_id=user_id, book_id=book.id, price=book.price, receipt=receipt)
            )

        invoice_number = "INV-" + uuid4().hex[:8].upper()
        lines = [
            f"Invoice {invoice_number}",
            f"Date: {datetime.now(UTC):%Y-%m-%d %H:%M}",
            f"Customer: {user.full_name} <{user.email}>",
            "-" * 60,
        ]
        for book in books:
            lines.append(f"{book.title:<40}{book.price!s:>20}")
        lines.append("-" * 60)
        lines.append(f"{'Subtotal':<40}{subtotal!s:>20}")
        if discount_name:
            lines.append(f"{'Discount (' + discount_name + ')':<40}{'-' + str(discount):>20}")
        lines.append(f"{'Total':<40}{total!s:>20}")
        invoice_text = "\n".join(lines)

        if send_email:
            message = EmailMessage()
            message["From"] = "no-reply@bookhub.uz"
            message["To"] = user.email
            message["Subject"] = f"BookHub invoice {invoice_number}"
            message.set_content(invoice_text)
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
                smtp.send_message(message)

        return invoice_text
