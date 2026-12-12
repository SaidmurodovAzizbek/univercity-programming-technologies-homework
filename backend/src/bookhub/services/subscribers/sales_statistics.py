from collections import Counter
from uuid import UUID

from bookhub.domain.events.models import BookPurchased
from bookhub.domain.shared.money import Money


class SalesStatistics:
    def __init__(self) -> None:
        self._copies_sold: Counter[UUID] = Counter()
        self._titles: dict[UUID, str] = {}
        self._revenue = Money.zero()

    def __call__(self, event: BookPurchased) -> None:
        self._copies_sold[event.book_id] += 1
        self._titles[event.book_id] = event.book_title
        self._revenue += event.price

    @property
    def total_revenue(self) -> Money:
        return self._revenue

    def copies_sold(self, book_id: UUID) -> int:
        return self._copies_sold[book_id]

    def bestsellers(self, limit: int = 5) -> list[tuple[str, int]]:
        return [
            (self._titles[book_id], copies)
            for book_id, copies in self._copies_sold.most_common(limit)
        ]
