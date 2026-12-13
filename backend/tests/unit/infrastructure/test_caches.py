from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import fakeredis
import pytest

from bookhub.core.config import Settings
from bookhub.infrastructure.cache.factory import build_cache
from bookhub.infrastructure.cache.in_memory import InMemoryCache
from bookhub.infrastructure.cache.redis_cache import RedisCache
from bookhub.services.cache import Cache


@pytest.fixture
def redis_client() -> Iterator[fakeredis.FakeRedis]:
    client = fakeredis.FakeRedis(decode_responses=True)
    yield client
    client.flushall()


@pytest.fixture(params=["memory", "redis"])
def cache(request: pytest.FixtureRequest, redis_client: fakeredis.FakeRedis) -> Cache:
    return InMemoryCache() if request.param == "memory" else RedisCache(redis_client)


def test_cache_stores_and_deletes_values(cache: Cache) -> None:
    cache.set("book:1", "Nido", timedelta(minutes=1))

    assert cache.get("book:1") == "Nido"
    cache.delete("book:1")
    assert cache.get("book:1") is None


def test_redis_cache_uses_namespace_and_ttl(redis_client: fakeredis.FakeRedis) -> None:
    RedisCache(redis_client, namespace="test").set("key", "value", timedelta(seconds=30))

    assert redis_client.get("test:key") == "value"
    assert 0 < redis_client.ttl("test:key") <= 30


def test_in_memory_cache_expires_entries() -> None:
    now = datetime(2026, 12, 13, tzinfo=UTC)
    clock = [now]
    cache = InMemoryCache(clock=lambda: clock[0])
    cache.set("key", "value", timedelta(seconds=10))

    clock[0] = now + timedelta(seconds=10)

    assert cache.get("key") is None


def test_factory_falls_back_to_memory_without_redis_url() -> None:
    settings = Settings(_env_file=None, redis_url=None)

    assert isinstance(build_cache(settings), InMemoryCache)


def test_factory_builds_redis_cache_from_url() -> None:
    settings = Settings(_env_file=None, redis_url="redis://localhost:6379/0")

    assert isinstance(build_cache(settings), RedisCache)
