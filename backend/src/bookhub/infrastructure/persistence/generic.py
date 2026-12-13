from typing import Protocol
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from bookhub.domain.shared.entity import Entity
from bookhub.domain.shared.errors import EntityNotFoundError
from bookhub.infrastructure.persistence.database import Base


class RecordMapper[EntityT: Entity, RecordT: Base](Protocol):
    def to_domain(self, record: RecordT) -> EntityT: ...

    def to_record(self, entity: EntityT) -> RecordT: ...

    def update_record(self, entity: EntityT, record: RecordT) -> None: ...


class SqlAlchemyRepository[EntityT: Entity, RecordT: Base]:
    def __init__(
        self,
        session: Session,
        record_type: type[RecordT],
        mapper: RecordMapper[EntityT, RecordT],
    ) -> None:
        self._session = session
        self._record_type = record_type
        self._mapper = mapper

    def create(self, entity: EntityT) -> EntityT:
        self._session.add(self._mapper.to_record(entity))
        self._session.flush()
        return entity

    def get_by_id(self, entity_id: UUID) -> EntityT | None:
        record = self._session.get(self._record_type, entity_id)
        return self._mapper.to_domain(record) if record else None

    def get_all(self) -> list[EntityT]:
        records = self._session.scalars(select(self._record_type))
        return [self._mapper.to_domain(record) for record in records]

    def update(self, entity: EntityT) -> EntityT:
        self._mapper.update_record(entity, self._require(entity.id))
        self._session.flush()
        return entity

    def delete(self, entity_id: UUID) -> None:
        self._session.delete(self._require(entity_id))
        self._session.flush()

    def _require(self, entity_id: UUID) -> RecordT:
        record = self._session.get(self._record_type, entity_id)
        if record is None:
            raise EntityNotFoundError(self._record_type.__name__.removesuffix("Record"), entity_id)
        return record
