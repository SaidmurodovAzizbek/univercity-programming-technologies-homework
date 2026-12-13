from bookhub.domain.invoices.models import Invoice
from bookhub.domain.shared.money import Money


class PlainTextInvoiceRenderer:
    LABEL_WIDTH = 40
    AMOUNT_WIDTH = 20

    def render(self, invoice: Invoice) -> str:
        separator = "-" * (self.LABEL_WIDTH + self.AMOUNT_WIDTH)
        rows = [
            f"Invoice {invoice.number}",
            f"Date: {invoice.issued_at:%Y-%m-%d %H:%M}",
            f"Customer: {invoice.customer_name} <{invoice.customer_email}>",
            separator,
            *(self._row(line.description, line.amount) for line in invoice.lines),
            separator,
            self._row("Subtotal", invoice.subtotal),
        ]
        if invoice.discount:
            discount_label = f"Discount ({invoice.discount.name})"
            rows.append(self._row(discount_label, invoice.discount_amount, sign="-"))
        rows.append(self._row("Total", invoice.total))
        return "\n".join(rows)

    def _row(self, label: str, amount: Money, sign: str = "") -> str:
        return f"{label:<{self.LABEL_WIDTH}}{sign + str(amount):>{self.AMOUNT_WIDTH}}"
