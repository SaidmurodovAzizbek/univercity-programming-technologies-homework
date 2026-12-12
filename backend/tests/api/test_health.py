from fastapi import status
from fastapi.testclient import TestClient

from bookhub.core.config import Settings


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "ok"


def test_health_reports_application_metadata(client: TestClient, settings: Settings) -> None:
    body = client.get("/api/v1/health").json()

    assert body["app_name"] == settings.app_name
    assert body["version"] == settings.app_version
    assert body["environment"] == "testing"


def test_unknown_route_returns_not_found(client: TestClient) -> None:
    response = client.get("/api/v1/unknown")

    assert response.status_code == status.HTTP_404_NOT_FOUND
