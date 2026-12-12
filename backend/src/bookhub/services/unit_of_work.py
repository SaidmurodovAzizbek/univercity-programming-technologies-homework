from types import TracebackType
from typing import Protocol, Self

from bookhub.domain.accounts.repositories import UserRepository
from bookhub.domain.catalog.repositories import BookRepository
from bookhub.domain.purchases.repositories import PurchaseRepository


class UnitOfWork(Protocol):
    books: BookRepository
    users: UserRepository
    purchases: PurchaseRepository

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
