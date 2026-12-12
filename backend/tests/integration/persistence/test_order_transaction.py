from uuid import uuid4

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Author, Book
from bookhub.domain.events.bus import EventBus
from bookhub.domain.events.models import DomainEvent
from bookhub.domain.payments.errors import PaymentDeclinedError
from bookhub.domain.pricing.discounts import DiscountCalculator
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.persistence.database import create_session_factory
from bookhub.infrastructure.persistence.models import OrderItemRecord, OrderRecord
from bookhub.infrastructure.persistence.repositories import SqlAlchemyUserRepository
from bookhub.infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork
from bookhub.services.order_service import OrderService


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    return create_session_factory(engine)


@pytest.fixture
def published() -> list[DomainEvent]:
    return []


@pytest.fixture
def service(session_factory: sessionmaker[Session], published: list[DomainEvent]) -> OrderService:
    events = EventBus()
    events.subscribe(DomainEvent, published.append)
    return OrderService(
        lambda: SqlAlchemyUnitOfWork(session_factory), DiscountCalculator([]), events
    )


@pytest.fixture
def catalog(session_factory: sessionmaker[Session]) -> list[Book]:
    author = Author("O'tkir Hoshimov")
    books = [
        Book(title="Dunyoning ishlari", price=Money.of(25_000), authors=[author]),
        Book(title="Ikki eshik orasi", price=Money.of(40_000), authors=[author]),
    ]
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        for book in books:
            uow.books.add(book)
        uow.commit()
    return books


def create_customer(session_factory: sessionmaker[Session], balance: int) -> User:
    customer = User(email=f"{uuid4().hex[:8]}@bookhub.uz", full_name="Mijoz")
    customer.wallet.top_up(Money.of(balance))
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users.add(customer)
        uow.commit()
    return customer


def count_rows(session_factory: sessionmaker[Session], model: type) -> int:
    with session_factory() as session:
        return session.scalar(select(func.count()).select_from(model)) or 0


def wallet_balance(session_factory: sessionmaker[Session], customer: User) -> Money:
    with session_factory() as session:
        return SqlAlchemyUserRepository(session).get(customer.id).wallet.balance


def test_successful_order_is_committed(
    service: OrderService,
    session_factory: sessionmaker[Session],
    catalog: list[Book],
    published: list[DomainEvent],
) -> None:
    customer = create_customer(session_factory, 100_000)

    service.place_order(customer.id, [book.id for book in catalog])

    assert count_rows(session_factory, OrderRecord) == 1
    assert count_rows(session_factory, OrderItemRecord) == 2
    assert wallet_balance(session_factory, customer) == Money.of(35_000)
    assert [type(event).__name__ for event in published] == [
        "BookPurchased",
        "BookPurchased",
        "CheckoutCompleted",
    ]


def test_failure_after_writes_rolls_back_everything(
    service: OrderService,
    session_factory: sessionmaker[Session],
    catalog: list[Book],
    published: list[DomainEvent],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    customer = create_customer(session_factory, 100_000)

    def fail_on_save(self: SqlAlchemyUserRepository, user: User) -> None:
        raise ConnectionError("Database connection lost")

    monkeypatch.setattr(SqlAlchemyUserRepository, "save", fail_on_save)

    with pytest.raises(ConnectionError):
        service.place_order(customer.id, [book.id for book in catalog])

    assert count_rows(session_factory, OrderRecord) == 0
    assert count_rows(session_factory, OrderItemRecord) == 0
    assert wallet_balance(session_factory, customer) == Money.of(100_000)
    assert published == []


def test_declined_payment_writes_nothing(
    service: OrderService,
    session_factory: sessionmaker[Session],
    catalog: list[Book],
    published: list[DomainEvent],
) -> None:
    customer = create_customer(session_factory, 10_000)

    with pytest.raises(PaymentDeclinedError):
        service.place_order(customer.id, [book.id for book in catalog])

    assert count_rows(session_factory, OrderRecord) == 0
    assert wallet_balance(session_factory, customer) == Money.of(10_000)
    assert published == []


def test_unit_of_work_without_commit_discards_changes(
    session_factory: sessionmaker[Session],
) -> None:
    customer = User(email="draft@bookhub.uz", full_name="Qoralama")

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users.add(customer)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        assert uow.users.get(customer.id) is None
