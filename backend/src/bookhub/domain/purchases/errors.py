from uuid import UUID

from bookhub.domain.shared.errors import DomainError


class BookAlreadyOwnedError(DomainError):
    def __init__(self, user_id: UUID, book_id: UUID) -> None:
        super().__init__(f"User '{user_id}' already owns book '{book_id}'")
        self.user_id = user_id
        self.book_id = book_id


class FreeBookPurchaseError(DomainError):
    def __init__(self, book_id: UUID) -> None:
        super().__init__(f"Book '{book_id}' is free and cannot be purchased")
        self.book_id = book_id


class EmptyCartError(DomainError):
    def __init__(self) -> None:
        super().__init__("Cart must contain at least one book")
