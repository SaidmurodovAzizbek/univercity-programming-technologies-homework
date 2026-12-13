from types import TracebackType
from typing import Self

from sqlalchemy.orm import Session, sessionmaker

from bookhub.infrastructure.persistence.repositories import (
    SqlAlchemyBookRepository,
    SqlAlchemyPurchaseRepository,
    SqlAlchemyUserRepository,
)


class SqlAlchemyUnitOfWork:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> Self:
        self._session = self._session_factory()
        self.books = SqlAlchemyBookRepository(self._session)
        self.users = SqlAlchemyUserRepository(self._session)
        self.purchases = SqlAlchemyPurchaseRepository(self._session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        session = self._require_session()
        try:
            session.rollback()
        finally:
            session.close()
            self._session = None

    def commit(self) -> None:
        self._require_session().commit()

    def rollback(self) -> None:
        self._require_session().rollback()

    def _require_session(self) -> Session:
        if self._session is None:
            raise RuntimeError("Unit of work is used outside of a 'with' block")
        return self._session
