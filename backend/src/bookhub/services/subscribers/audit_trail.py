import logging
from dataclasses import dataclass
from datetime import datetime

from bookhub.domain.events.models import DomainEvent

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class AuditRecord:
    event_name: str
    occurred_at: datetime


class AuditTrail:
    def __init__(self) -> None:
        self._records: list[AuditRecord] = []

    @property
    def records(self) -> tuple[AuditRecord, ...]:
        return tuple(self._records)

    def __call__(self, event: DomainEvent) -> None:
        record = AuditRecord(event_name=type(event).__name__, occurred_at=event.occurred_at)
        self._records.append(record)
        logger.info("Audit: %s at %s", record.event_name, record.occurred_at.isoformat())
