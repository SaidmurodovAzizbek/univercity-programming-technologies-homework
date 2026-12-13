from uuid import UUID

from bookhub.domain.shared.errors import DomainError, EntityNotFoundError


class BookNotFoundError(EntityNotFoundError):
    def __init__(self, book_id: UUID) -> None:
        super().__init__("Book", book_id)


class InvalidBookError(DomainError):
    pass


class InvalidEditionError(DomainError):
    pass


class DuplicateEditionError(DomainError):
    pass
