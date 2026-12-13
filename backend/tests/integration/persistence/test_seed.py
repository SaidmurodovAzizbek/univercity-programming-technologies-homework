from sqlalchemy import func, select
from sqlalchemy.orm import Session

from bookhub.infrastructure.persistence.models import BookRecord, OrderRecord, UserRecord
from bookhub.infrastructure.persistence.seed import SeedSummary, seed_database


def count(session: Session, model: type) -> int:
    return session.scalar(select(func.count()).select_from(model)) or 0


def test_seed_fills_empty_database(session: Session) -> None:
    summary = seed_database(session)

    assert summary == SeedSummary(books=8, users=3, purchases=4)
    assert count(session, BookRecord) == 8
    assert count(session, UserRecord) == 3
    assert count(session, OrderRecord) == 2


def test_seed_is_idempotent(session: Session) -> None:
    seed_database(session)

    assert seed_database(session) is None
    assert count(session, BookRecord) == 8
