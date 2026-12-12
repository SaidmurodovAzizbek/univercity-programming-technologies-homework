from uuid import uuid4

import pytest

from bookhub.domain.notes.commands import (
    CommandHistory,
    DeleteTextCommand,
    InsertTextCommand,
    NothingToRedoError,
    NothingToUndoError,
    ReplaceTextCommand,
)
from bookhub.domain.notes.document import InvalidEditError, ReadingNote


@pytest.fixture
def note() -> ReadingNote:
    return ReadingNote(user_id=uuid4(), book_id=uuid4())


@pytest.fixture
def history() -> CommandHistory:
    return CommandHistory()


def test_insert_delete_and_replace_are_undoable(note: ReadingNote, history: CommandHistory) -> None:
    history.execute(InsertTextCommand(note, 0, "Otabek va Kumush"))
    history.execute(DeleteTextCommand(note, 6, 10))
    history.execute(ReplaceTextCommand(note, 0, 6, "Qahramon"))
    assert note.text == "Qahramon"

    history.undo()
    assert note.text == "Otabek"
    history.undo()
    assert note.text == "Otabek va Kumush"
    history.undo()
    assert note.text == ""


def test_redo_reapplies_undone_commands(note: ReadingNote, history: CommandHistory) -> None:
    history.execute(InsertTextCommand(note, 0, "Birinchi"))
    history.execute(InsertTextCommand(note, 8, " fikr"))
    history.undo()
    history.undo()

    history.redo()
    history.redo()

    assert note.text == "Birinchi fikr"
    assert not history.can_redo


def test_new_command_clears_redo_stack(note: ReadingNote, history: CommandHistory) -> None:
    history.execute(InsertTextCommand(note, 0, "A"))
    history.undo()

    history.execute(InsertTextCommand(note, 0, "B"))

    assert not history.can_redo
    assert note.text == "B"


def test_empty_history_raises_errors(history: CommandHistory) -> None:
    with pytest.raises(NothingToUndoError):
        history.undo()
    with pytest.raises(NothingToRedoError):
        history.redo()


def test_history_keeps_only_last_commands(note: ReadingNote) -> None:
    history = CommandHistory(limit=2)
    for letter in "abc":
        history.execute(InsertTextCommand(note, len(note.text), letter))

    history.undo()
    history.undo()

    assert note.text == "a"
    assert not history.can_undo


def test_invalid_positions_are_rejected(note: ReadingNote, history: CommandHistory) -> None:
    with pytest.raises(InvalidEditError):
        history.execute(InsertTextCommand(note, 5, "x"))
    with pytest.raises(InvalidEditError):
        history.execute(DeleteTextCommand(note, 0, 1))
    assert not history.can_undo
