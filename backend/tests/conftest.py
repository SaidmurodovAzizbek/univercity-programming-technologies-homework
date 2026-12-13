from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from bookhub.core.config import Environment, Settings, get_settings
from bookhub.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(environment=Environment.TESTING, debug=False, _env_file=None)


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app) as test_client:
        yield test_client
