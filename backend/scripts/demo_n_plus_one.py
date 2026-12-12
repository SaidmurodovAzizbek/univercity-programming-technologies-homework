from sqlalchemy import select

from bookhub.core.config import get_settings
from bookhub.infrastructure.persistence.database import (
    create_database_engine,
    create_session_factory,
)
from bookhub.infrastructure.persistence.models import BookRecord
from bookhub.infrastructure.persistence.query_counter import QueryCounter
from bookhub.infrastructure.persistence.repositories import SqlAlchemyBookRepository


def main() -> None:
    engine = create_database_engine(get_settings().database_url)
    session_factory = create_session_factory(engine)

    with session_factory() as session, QueryCounter(engine) as naive:
        for record in session.scalars(select(BookRecord)):
            authors = ", ".join(author.full_name for author in record.authors)
            print(f"  {record.title} — {authors}")
    print(f"Lazy loading: {naive.count} ta SQL so'rov (1 + N)")

    with session_factory() as session, QueryCounter(engine) as optimized:
        books = SqlAlchemyBookRepository(session).list_all()
    print(f"selectinload: {optimized.count} ta SQL so'rov, {len(books)} ta kitob")
    for statement in optimized.statements:
        print(f"  {' '.join(statement.split())[:90]}...")
    engine.dispose()


if __name__ == "__main__":
    main()
