from uuid import uuid4

from bookhub.domain.events.bus import BufferedEventPublisher, EventBus
from bookhub.domain.events.models import BookPurchased, CheckoutCompleted, DomainEvent
from bookhub.domain.invoices.models import Invoice
from bookhub.domain.shared.money import Money


def make_book_purchased() -> BookPurchased:
    return BookPurchased(user_id=uuid4(), book_id=uuid4(), book_title="Nido", price=Money.of(10))


def test_subscribers_receive_events_of_their_type() -> None:
    bus = EventBus()
    received: list[BookPurchased] = []
    bus.subscribe(BookPurchased, received.append)
    event = make_book_purchased()

    bus.publish(event)
    bus.publish(
        CheckoutCompleted(
            user_id=uuid4(),
            customer_email="a@b.uz",
            invoice=Invoice(customer_name="A", customer_email="a@b.uz", lines=()),
        )
    )

    assert received == [event]


def test_base_event_subscribers_receive_every_event() -> None:
    bus = EventBus()
    received: list[DomainEvent] = []
    bus.subscribe(DomainEvent, received.append)

    bus.publish(make_book_purchased())
    bus.publish(make_book_purchased())

    assert len(received) == 2


def test_multiple_subscribers_are_notified() -> None:
    bus = EventBus()
    first: list[DomainEvent] = []
    second: list[DomainEvent] = []
    bus.subscribe(BookPurchased, first.append)
    bus.subscribe(BookPurchased, second.append)

    bus.publish(make_book_purchased())

    assert len(first) == len(second) == 1


def test_cancelled_subscription_stops_receiving_events() -> None:
    bus = EventBus()
    received: list[DomainEvent] = []
    subscription = bus.subscribe(BookPurchased, received.append)

    subscription.cancel()
    subscription.cancel()
    bus.publish(make_book_purchased())

    assert received == []
    assert not subscription.is_active
    assert bus.subscriber_count(BookPurchased) == 0


def test_publishing_without_subscribers_does_nothing() -> None:
    EventBus().publish(make_book_purchased())


def test_buffered_publisher_releases_events_in_order() -> None:
    bus = EventBus()
    received: list[DomainEvent] = []
    bus.subscribe(DomainEvent, received.append)
    buffer = BufferedEventPublisher()
    first, second = make_book_purchased(), make_book_purchased()

    buffer.publish(first)
    buffer.publish(second)
    assert received == []

    buffer.release_to(bus)

    assert received == [first, second]
    assert buffer.pending == ()


def test_discarded_events_are_never_published() -> None:
    buffer = BufferedEventPublisher()
    buffer.publish(make_book_purchased())

    buffer.discard()

    assert buffer.pending == ()
