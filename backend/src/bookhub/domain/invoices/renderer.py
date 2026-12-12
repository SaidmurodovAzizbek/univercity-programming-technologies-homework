from typing import Protocol

from bookhub.domain.invoices.models import Invoice


class InvoiceRenderer(Protocol):
    def render(self, invoice: Invoice) -> str: ...
