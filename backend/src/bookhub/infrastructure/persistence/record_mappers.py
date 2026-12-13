from bookhub.domain.accounts.models import User
from bookhub.domain.catalog.models import Author, Genre
from bookhub.infrastructure.persistence.mappers import (
    author_to_domain,
    copy_user_to_record,
    genre_to_domain,
    user_to_domain,
)
from bookhub.infrastructure.persistence.models import AuthorRecord, GenreRecord, UserRecord


class AuthorMapper:
    def to_domain(self, record: AuthorRecord) -> Author:
        return author_to_domain(record)

    def to_record(self, entity: Author) -> AuthorRecord:
        return AuthorRecord(id=entity.id, full_name=entity.full_name)

    def update_record(self, entity: Author, record: AuthorRecord) -> None:
        record.full_name = entity.full_name


class GenreMapper:
    def to_domain(self, record: GenreRecord) -> Genre:
        return genre_to_domain(record)

    def to_record(self, entity: Genre) -> GenreRecord:
        return GenreRecord(id=entity.id, name=entity.name)

    def update_record(self, entity: Genre, record: GenreRecord) -> None:
        record.name = entity.name


class UserMapper:
    def to_domain(self, record: UserRecord) -> User:
        return user_to_domain(record)

    def to_record(self, entity: User) -> UserRecord:
        record = UserRecord(id=entity.id)
        copy_user_to_record(entity, record)
        return record

    def update_record(self, entity: User, record: UserRecord) -> None:
        copy_user_to_record(entity, record)
