from abc import ABC, abstractmethod
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

from bookhub.domain.catalog.errors import InvalidEditionError

_MEGABYTE_PRECISION = Decimal("0.01")
_BYTES_IN_MEGABYTE = Decimal(1024 * 1024)


class EditionFormat(StrEnum):
    PDF = "pdf"
    EPUB = "epub"
    AUDIO = "audio"


class BookEdition(ABC):
    @property
    @abstractmethod
    def format(self) -> EditionFormat: ...

    @abstractmethod
    def estimated_completion_time(self) -> timedelta: ...

    @abstractmethod
    def file_size_mb(self) -> Decimal: ...

    def summary(self) -> str:
        hours, remainder = divmod(int(self.estimated_completion_time().total_seconds()), 3600)
        minutes = remainder // 60
        return f"{self.format.upper()}: {self.file_size_mb()} MB, ~{hours}h {minutes:02d}m"

    @staticmethod
    def _to_megabytes(size_in_bytes: Decimal) -> Decimal:
        return (size_in_bytes / _BYTES_IN_MEGABYTE).quantize(
            _MEGABYTE_PRECISION, rounding=ROUND_HALF_UP
        )

    @staticmethod
    def _require_positive(value: int, field_name: str) -> int:
        if value <= 0:
            raise InvalidEditionError(f"{field_name} must be positive, got {value}")
        return value


class PdfEdition(BookEdition):
    MINUTES_PER_PAGE = 2
    BYTES_PER_PAGE = Decimal(150 * 1024)

    def __init__(self, page_count: int) -> None:
        self._page_count = self._require_positive(page_count, "page_count")

    @property
    def page_count(self) -> int:
        return self._page_count

    @page_count.setter
    def page_count(self, value: int) -> None:
        self._page_count = self._require_positive(value, "page_count")

    @property
    def format(self) -> EditionFormat:
        return EditionFormat.PDF

    def estimated_completion_time(self) -> timedelta:
        return timedelta(minutes=self._page_count * self.MINUTES_PER_PAGE)

    def file_size_mb(self) -> Decimal:
        return self._to_megabytes(self._page_count * self.BYTES_PER_PAGE)


class EpubEdition(BookEdition):
    WORDS_PER_MINUTE = 200
    BYTES_PER_WORD = Decimal(6)

    def __init__(self, word_count: int) -> None:
        self._word_count = self._require_positive(word_count, "word_count")

    @property
    def word_count(self) -> int:
        return self._word_count

    @word_count.setter
    def word_count(self, value: int) -> None:
        self._word_count = self._require_positive(value, "word_count")

    @property
    def format(self) -> EditionFormat:
        return EditionFormat.EPUB

    def estimated_completion_time(self) -> timedelta:
        return timedelta(minutes=self._word_count / self.WORDS_PER_MINUTE)

    def file_size_mb(self) -> Decimal:
        return self._to_megabytes(self._word_count * self.BYTES_PER_WORD)


class AudioEdition(BookEdition):
    DEFAULT_BITRATE_KBPS = 128

    def __init__(self, duration: timedelta, bitrate_kbps: int = DEFAULT_BITRATE_KBPS) -> None:
        self._duration = self._require_positive_duration(duration)
        self._bitrate_kbps = self._require_positive(bitrate_kbps, "bitrate_kbps")

    @property
    def duration(self) -> timedelta:
        return self._duration

    @duration.setter
    def duration(self, value: timedelta) -> None:
        self._duration = self._require_positive_duration(value)

    @property
    def bitrate_kbps(self) -> int:
        return self._bitrate_kbps

    @bitrate_kbps.setter
    def bitrate_kbps(self, value: int) -> None:
        self._bitrate_kbps = self._require_positive(value, "bitrate_kbps")

    @property
    def format(self) -> EditionFormat:
        return EditionFormat.AUDIO

    def estimated_completion_time(self) -> timedelta:
        return self._duration

    def file_size_mb(self) -> Decimal:
        seconds = Decimal(int(self._duration.total_seconds()))
        size_in_bytes = seconds * self._bitrate_kbps * 1000 / 8
        return self._to_megabytes(size_in_bytes)

    @staticmethod
    def _require_positive_duration(duration: timedelta) -> timedelta:
        if duration <= timedelta(0):
            raise InvalidEditionError(f"duration must be positive, got {duration}")
        return duration
