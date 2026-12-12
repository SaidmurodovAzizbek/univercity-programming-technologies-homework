from types import TracebackType
from typing import Any, Self

from sqlalchemy import Engine, event


class QueryCounter:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._statements: list[str] = []

    @property
    def count(self) -> int:
        return len(self._statements)

    @property
    def statements(self) -> tuple[str, ...]:
        return tuple(self._statements)

    def __enter__(self) -> Self:
        event.listen(self._engine, "before_cursor_execute", self._record)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        event.remove(self._engine, "before_cursor_execute", self._record)

    def _record(
        self,
        connection: Any,
        cursor: Any,
        statement: str,
        parameters: Any,
        context: Any,
        executemany: bool,
    ) -> None:
        self._statements.append(statement)
