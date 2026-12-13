from datetime import datetime
from uuid import UUID

from bookhub.domain.catalog.models import Book
from bookhub.domain.purchases.errors import BookAlreadyOwnedError, FreeBookPurchaseError
from bookhub.domain.purchases.repositories import PurchaseRepository


def ensure_book_is_purchasable(
    book: Book, user_id: UUID, purchases: PurchaseRepository, at: datetime
) -> None:
    if book.is_free:
        raise FreeBookPurchaseError(book.id)
    if purchases.has_active_access(user_id, book.id, at):
        raise BookAlreadyOwnedError(user_id, book.id)
