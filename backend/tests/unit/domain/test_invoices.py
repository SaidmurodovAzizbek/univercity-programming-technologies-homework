from datetime import UTC, datetime

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.invoices.models import Invoice, InvoiceLine
from bookhub.domain.pricing.discounts import AppliedDiscount
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.invoices.plain_text import PlainTextInvoiceRenderer


def make_invoice(discount: AppliedDiscount | None = None) -> Invoice:
    return Invoice(
        customer_name="Ali Valiyev",
        customer_email="ali@bookhub.uz",
        lines=(InvoiceLine("Nido", Money.of(10_000)), InvoiceLine("Oltin devor", Money.of(20_000))),
        discount=discount,
        number="INV-TEST0001",
        issued_at=datetime(2026, 12, 13, 10, 30, tzinfo=UTC),
    )


def test_totals_are_calculated_from_lines_and_discount() -> None:
    invoice = make_invoice(AppliedDiscount("Promo", Money.of(3_000)))

    assert invoice.subtotal == Money.of(30_000)
    assert invoice.discount_amount == Money.of(3_000)
    assert invoice.total == Money.of(27_000)


def test_issue_builds_lines_from_books() -> None:
    customer = User(email="ali@bookhub.uz", full_name="Ali Valiyev")
    book = Book(title="Nido", price=Money.of(10_000), authors=[Author("Erkin Vohidov")])

    invoice = Invoice.issue(customer, [book], discount=None)

    assert invoice.lines == (InvoiceLine("Nido", Money.of(10_000)),)
    assert invoice.number.startswith("INV-")
    assert invoice.total == Money.of(10_000)


def test_plain_text_renderer_lists_lines_and_totals() -> None:
    invoice = make_invoice(AppliedDiscount("Promo", Money.of(3_000)))

    text = PlainTextInvoiceRenderer().render(invoice)

    assert text.splitlines()[0] == "Invoice INV-TEST0001"
    assert "Date: 2026-12-13 10:30" in text
    assert "Discount (Promo)" in text
    assert text.splitlines()[-1].endswith("27,000.00 UZS")


def test_renderer_omits_discount_row_without_discount() -> None:
    assert "Discount" not in PlainTextInvoiceRenderer().render(make_invoice())
