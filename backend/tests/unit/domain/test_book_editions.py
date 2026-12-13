from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal

import pytest

from bookhub.domain.catalog.editions import (
    AudioEdition,
    BookEdition,
    EditionFormat,
    EpubEdition,
    PdfEdition,
)
from bookhub.domain.catalog.errors import InvalidEditionError


def test_book_edition_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        BookEdition()


@pytest.mark.parametrize(
    ("edition", "expected_format", "expected_time", "expected_size"),
    [
        (PdfEdition(page_count=300), EditionFormat.PDF, timedelta(hours=10), Decimal("43.95")),
        (EpubEdition(word_count=60_000), EditionFormat.EPUB, timedelta(hours=5), Decimal("0.34")),
        (
            AudioEdition(duration=timedelta(hours=1), bitrate_kbps=128),
            EditionFormat.AUDIO,
            timedelta(hours=1),
            Decimal("54.93"),
        ),
    ],
    ids=["pdf", "epub", "audio"],
)
def test_each_edition_calculates_its_own_metrics(
    edition: BookEdition,
    expected_format: EditionFormat,
    expected_time: timedelta,
    expected_size: Decimal,
) -> None:
    assert edition.format is expected_format
    assert edition.estimated_completion_time() == expected_time
    assert edition.file_size_mb() == expected_size


def test_summary_uses_polymorphic_metrics() -> None:
    assert PdfEdition(page_count=90).summary() == "PDF: 13.18 MB, ~3h 00m"


def test_setter_validates_new_value() -> None:
    edition = PdfEdition(page_count=100)

    edition.page_count = 150

    assert edition.page_count == 150
    with pytest.raises(InvalidEditionError):
        edition.page_count = 0


@pytest.mark.parametrize(
    "create_edition",
    [
        lambda: PdfEdition(page_count=0),
        lambda: EpubEdition(word_count=-5),
        lambda: AudioEdition(duration=timedelta(0)),
        lambda: AudioEdition(duration=timedelta(minutes=5), bitrate_kbps=0),
    ],
    ids=["pdf-pages", "epub-words", "audio-duration", "audio-bitrate"],
)
def test_invalid_values_are_rejected(create_edition: Callable[[], BookEdition]) -> None:
    with pytest.raises(InvalidEditionError):
        create_edition()
