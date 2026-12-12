from uuid import uuid4

from bookhub.domain.notes.commands import (
    CommandHistory,
    DeleteTextCommand,
    InsertTextCommand,
    ReplaceTextCommand,
)
from bookhub.domain.notes.document import ReadingNote


def main() -> None:
    note = ReadingNote(user_id=uuid4(), book_id=uuid4())
    history = CommandHistory()

    steps = [
        ("Yozish", InsertTextCommand(note, 0, "Otabek Marg'ilonga keldi.")),
        ("Qo'shish", InsertTextCommand(note, 25, " Kumush bilan tanishdi.")),
        ("Almashtirish", ReplaceTextCommand(note, 0, 6, "Yosh savdogar")),
        ("O'chirish", DeleteTextCommand(note, 31, 23)),
    ]
    for label, command in steps:
        history.execute(command)
        print(f"{label:<14}| {note.text}")

    for label, action in [("Undo", history.undo), ("Undo", history.undo), ("Redo", history.redo)]:
        action()
        print(f"{label:<14}| {note.text}")


if __name__ == "__main__":
    main()
