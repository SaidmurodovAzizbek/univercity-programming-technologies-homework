from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect

from bookhub.infrastructure.persistence.database import create_database_engine
from bookhub.infrastructure.persistence.models import Base

BACKEND_DIR = Path(__file__).resolve().parents[3]


@pytest.fixture
def database(tmp_path: Path) -> tuple[Config, Engine]:
    url = f"sqlite:///{tmp_path / 'migrations.db'}"
    config = Config(BACKEND_DIR / "alembic.ini")
    config.set_main_option("sqlalchemy.url", url)
    return config, create_database_engine(url)


def test_migrations_match_orm_models(database: tuple[Config, Engine]) -> None:
    config, engine = database

    command.upgrade(config, "head")

    with engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []


def test_isbn_column_appears_in_second_migration(database: tuple[Config, Engine]) -> None:
    config, engine = database

    command.upgrade(config, "0001")
    columns_before = {column["name"] for column in inspect(engine).get_columns("books")}
    command.upgrade(config, "0002")
    columns_after = {column["name"] for column in inspect(engine).get_columns("books")}

    assert "isbn" not in columns_before
    assert "isbn" in columns_after


def test_downgrade_removes_all_tables(database: tuple[Config, Engine]) -> None:
    config, engine = database
    command.upgrade(config, "head")

    command.downgrade(config, "base")

    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
