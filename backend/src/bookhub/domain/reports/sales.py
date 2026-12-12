from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from functools import reduce
from uuid import UUID

from bookhub.domain.purchases.models import Purchase
from bookhub.domain.shared.errors import DomainError
from bookhub.domain.shared.money import Money


class InvalidReportError(DomainError):
    pass


@dataclass(frozen=True, slots=True)
class BookSalesSummary:
    title: str
    copies_sold: int
    revenue: Money


@dataclass(frozen=True, slots=True)
class SalesReport:
    title: str
    period_start: date
    period_end: date
    purchase_count: int
    unique_customers: int
    total_revenue: Money
    top_books: tuple[BookSalesSummary, ...]
    prepared_by: str | None
    generated_at: datetime


class SalesReportBuilder:
    DEFAULT_TOP_LIMIT = 10
    MAX_TOP_LIMIT = 50

    def __init__(self, title: str) -> None:
        if not title.strip():
            raise InvalidReportError("Report title cannot be empty")
        self._title = title.strip()
        self._period: tuple[date, date] | None = None
        self._purchases: list[Purchase] = []
        self._book_titles: Mapping[UUID, str] = {}
        self._top_limit = self.DEFAULT_TOP_LIMIT
        self._prepared_by: str | None = None

    def for_period(self, start: date, end: date) -> SalesReportBuilder:
        if start > end:
            raise InvalidReportError(f"Period start {start} is after end {end}")
        self._period = (start, end)
        return self

    def with_purchases(self, purchases: Iterable[Purchase]) -> SalesReportBuilder:
        self._purchases = list(purchases)
        return self

    def with_book_titles(self, titles: Mapping[UUID, str]) -> SalesReportBuilder:
        self._book_titles = dict(titles)
        return self

    def top(self, limit: int) -> SalesReportBuilder:
        if not 1 <= limit <= self.MAX_TOP_LIMIT:
            raise InvalidReportError(f"Top limit must be between 1 and {self.MAX_TOP_LIMIT}")
        self._top_limit = limit
        return self

    def prepared_by(self, author: str) -> SalesReportBuilder:
        self._prepared_by = author.strip() or None
        return self

    def build(self, generated_at: datetime) -> SalesReport:
        if self._period is None:
            raise InvalidReportError("Report period is required")
        start, end = self._period
        purchases = [p for p in self._purchases if start <= p.purchased_at.date() <= end]
        return SalesReport(
            title=self._title,
            period_start=start,
            period_end=end,
            purchase_count=len(purchases),
            unique_customers=len({purchase.user_id for purchase in purchases}),
            total_revenue=_sum_prices(purchases),
            top_books=self._summarize_top_books(purchases),
            prepared_by=self._prepared_by,
            generated_at=generated_at,
        )

    def _summarize_top_books(self, purchases: list[Purchase]) -> tuple[BookSalesSummary, ...]:
        purchases_by_book: dict[UUID, list[Purchase]] = defaultdict(list)
        for purchase in purchases:
            purchases_by_book[purchase.book_id].append(purchase)
        summaries = [
            BookSalesSummary(
                title=self._book_titles.get(book_id, str(book_id)),
                copies_sold=len(book_purchases),
                revenue=_sum_prices(book_purchases),
            )
            for book_id, book_purchases in purchases_by_book.items()
        ]
        summaries.sort(key=lambda summary: (summary.revenue.amount, summary.title), reverse=True)
        return tuple(summaries[: self._top_limit])


def _sum_prices(purchases: Iterable[Purchase]) -> Money:
    return reduce(lambda total, purchase: total + purchase.price, purchases, Money.zero())
