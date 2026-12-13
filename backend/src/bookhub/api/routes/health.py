from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from bookhub.core.config import Environment, Settings, get_settings

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"]
    app_name: str
    version: str
    environment: Environment


@router.get("", response_model=HealthResponse)
def check_health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )
