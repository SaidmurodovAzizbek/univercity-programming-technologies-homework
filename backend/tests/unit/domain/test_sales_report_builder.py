from collections.abc import Callable
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from bookhub.domain.payments.receipts import PaymentMethodType, PaymentReceipt
from bookhub.domain.purchases.models import Purchase
from bookhub.domain.reports.sales import InvalidReportError, SalesReportBuilder
from bookhub.domain.shared.money import Money

GENERATED_AT = datetime(2026, 12, 31, 18, 0, tzinfo=UTC)
NIDO = uuid4()
DEVOR = uuid4()
TITLES = {NIDO: "Nido", DEVOR: "Oltin devor"}


def make_purchase(book_id: UUID, price: int, day: int, user_id: UUID | None = None) -> Purchase:
    receipt = PaymentReceipt(
        method=PaymentMethodType.WALLET,
        amount=Money.of(price),
        reference="WALLET",
        paid_at=datetime(2026, 12, day, 12, 0, tzinfo=UTC),
    )
    return Purchase(
        user_id=user_id or uuid4(), book_id=book_id, price=Money.of(price), receipt=receipt
    )


def test_builder_creates_report_with_fluent_interface() -> None:
    customer = uuid4()
    purchases = [
        make_purchase(NIDO, 10_000, 1, customer),
        make_purchase(NIDO, 10_000, 2),
        make_purchase(DEVOR, 25_000, 3, customer),
    ]

    report = (
        SalesReportBuilder("Dekabr savdosi")
        .for_period(date(2026, 12, 1), date(2026, 12, 31))
        .with_purchases(purchases)
        .with_book_titles(TITLES)
        .top(5)
        .prepared_by("Administrator")
        .build(GENERATED_AT)
    )

    assert report.purchase_count == 3
    assert report.unique_customers == 2
    assert report.total_revenue == Money.of(45_000)
    assert [book.title for book in report.top_books] == ["Oltin devor", "Nido"]
    assert report.top_books[1].copies_sold == 2
    assert report.prepared_by == "Administrator"


def test_purchases_outside_period_are_ignored() -> None:
    report = (
        SalesReportBuilder("Hafta")
        .for_period(date(2026, 12, 1), date(2026, 12, 7))
        .with_purchases([make_purchase(NIDO, 10_000, 3), make_purchase(NIDO, 10_000, 20)])
        .build(GENERATED_AT)
    )

    assert report.purchase_count == 1


def test_optional_fields_have_defaults() -> None:
    report = (
        SalesReportBuilder("Bo'sh hisobot")
        .for_period(date(2026, 12, 1), date(2026, 12, 31))
        .build(GENERATED_AT)
    )

    assert report.total_revenue == Money.zero()
    assert report.top_books == ()
    assert report.prepared_by is None


def test_top_limit_cuts_the_list() -> None:
    report = (
        SalesReportBuilder("Top 1")
        .for_period(date(2026, 12, 1), date(2026, 12, 31))
        .with_purchases([make_purchase(NIDO, 10_000, 1), make_purchase(DEVOR, 25_000, 1)])
        .with_book_titles(TITLES)
        .top(1)
        .build(GENERATED_AT)
    )

    assert [book.title for book in report.top_books] == ["Oltin devor"]


def test_period_is_required() -> None:
    with pytest.raises(InvalidReportError):
        SalesReportBuilder("Davrsiz").build(GENERATED_AT)


@pytest.mark.parametrize(
    "configure",
    [
        lambda: SalesReportBuilder(" "),
        lambda: SalesReportBuilder("X").for_period(date(2026, 12, 31), date(2026, 12, 1)),
        lambda: SalesReportBuilder("X").top(0),
        lambda: SalesReportBuilder("X").top(100),
    ],
    ids=["empty-title", "reversed-period", "zero-limit", "too-large-limit"],
)
def test_invalid_configuration_is_rejected(configure: Callable[[], object]) -> None:
    with pytest.raises(InvalidReportError):
        configure()
