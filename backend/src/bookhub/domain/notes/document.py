from dataclasses import dataclass, field
from uuid import UUID, uuid4

from bookhub.domain.shared.entity import Entity
from bookhub.domain.shared.errors import DomainError


class InvalidEditError(DomainError):
    pass


@dataclass(eq=False)
class ReadingNote(Entity):
    user_id: UUID
    book_id: UUID
    _text: str = field(default="", init=False, repr=False)
    id: UUID = field(default_factory=uuid4)

    @property
    def text(self) -> str:
        return self._text

    def insert(self, position: int, fragment: str) -> None:
        self._ensure_position(position)
        self._text = self._text[:position] + fragment + self._text[position:]

    def delete(self, position: int, length: int) -> str:
        if length <= 0:
            raise InvalidEditError(f"Delete length must be positive, got {length}")
        self._ensure_position(position + length)
        self._ensure_position(position)
        removed = self._text[position : position + length]
        self._text = self._text[:position] + self._text[position + length :]
        return removed

    def _ensure_position(self, position: int) -> None:
        if not 0 <= position <= len(self._text):
            raise InvalidEditError(f"Position {position} is outside the note")
