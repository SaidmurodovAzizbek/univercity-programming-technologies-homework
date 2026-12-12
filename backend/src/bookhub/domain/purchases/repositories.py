from datetime import datetime
from typing import Protocol
from uuid import UUID

from bookhub.domain.purchases.models import Purchase


class PurchaseRepository(Protocol):
    def add(self, purchase: Purchase) -> None: ...

    def list_by_user(self, user_id: UUID) -> list[Purchase]: ...

    def has_active_access(self, user_id: UUID, book_id: UUID, at: datetime) -> bool: ...

    def list_all(self) -> list[Purchase]: ...
