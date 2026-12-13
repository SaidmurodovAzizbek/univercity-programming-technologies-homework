from collections import defaultdict
from collections.abc import Callable
from typing import Protocol

from bookhub.domain.events.models import DomainEvent

type EventHandler[E: DomainEvent] = Callable[[E], None]


class EventPublisher(Protocol):
    def publish(self, event: DomainEvent) -> None: ...


class Subscription:
    def __init__(self, unsubscribe: Callable[[], None]) -> None:
        self._unsubscribe = unsubscribe
        self._active = True

    @property
    def is_active(self) -> bool:
        return self._active

    def cancel(self) -> None:
        if self._active:
            self._unsubscribe()
            self._active = False


class EventBus:
    def __init__(self) -> None:
        self._handlers: defaultdict[type[DomainEvent], list[EventHandler]] = defaultdict(list)

    def subscribe[E: DomainEvent](
        self, event_type: type[E], handler: EventHandler[E]
    ) -> Subscription:
        self._handlers[event_type].append(handler)
        return Subscription(lambda: self._handlers[event_type].remove(handler))

    def publish(self, event: DomainEvent) -> None:
        for event_type in type(event).__mro__:
            for handler in list(self._handlers.get(event_type, ())):
                handler(event)

    def subscriber_count(self, event_type: type[DomainEvent]) -> int:
        return len(self._handlers.get(event_type, ()))


class BufferedEventPublisher:
    def __init__(self) -> None:
        self._pending: list[DomainEvent] = []

    @property
    def pending(self) -> tuple[DomainEvent, ...]:
        return tuple(self._pending)

    def publish(self, event: DomainEvent) -> None:
        self._pending.append(event)

    def release_to(self, publisher: EventPublisher) -> None:
        pending, self._pending = self._pending, []
        for event in pending:
            publisher.publish(event)

    def discard(self) -> None:
        self._pending.clear()
