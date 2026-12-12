from abc import ABC, abstractmethod

from bookhub.domain.notes.document import ReadingNote
from bookhub.domain.shared.errors import DomainError


class NothingToUndoError(DomainError):
    pass


class NothingToRedoError(DomainError):
    pass


class EditCommand(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...


class InsertTextCommand(EditCommand):
    def __init__(self, note: ReadingNote, position: int, text: str) -> None:
        self._note = note
        self._position = position
        self._text = text

    def execute(self) -> None:
        self._note.insert(self._position, self._text)

    def undo(self) -> None:
        self._note.delete(self._position, len(self._text))


class DeleteTextCommand(EditCommand):
    def __init__(self, note: ReadingNote, position: int, length: int) -> None:
        self._note = note
        self._position = position
        self._length = length
        self._removed = ""

    def execute(self) -> None:
        self._removed = self._note.delete(self._position, self._length)

    def undo(self) -> None:
        self._note.insert(self._position, self._removed)


class ReplaceTextCommand(EditCommand):
    def __init__(self, note: ReadingNote, position: int, length: int, text: str) -> None:
        self._delete = DeleteTextCommand(note, position, length)
        self._insert = InsertTextCommand(note, position, text)

    def execute(self) -> None:
        self._delete.execute()
        self._insert.execute()

    def undo(self) -> None:
        self._insert.undo()
        self._delete.undo()


class CommandHistory:
    def __init__(self, limit: int = 100) -> None:
        self._limit = limit
        self._undo_stack: list[EditCommand] = []
        self._redo_stack: list[EditCommand] = []

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def execute(self, command: EditCommand) -> None:
        command.execute()
        self._undo_stack.append(command)
        if len(self._undo_stack) > self._limit:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> None:
        if not self._undo_stack:
            raise NothingToUndoError("There is nothing to undo")
        command = self._undo_stack.pop()
        command.undo()
        self._redo_stack.append(command)

    def redo(self) -> None:
        if not self._redo_stack:
            raise NothingToRedoError("There is nothing to redo")
        command = self._redo_stack.pop()
        command.execute()
        self._undo_stack.append(command)
