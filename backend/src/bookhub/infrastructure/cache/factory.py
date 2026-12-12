from redis import Redis

from bookhub.core.config import Settings
from bookhub.infrastructure.cache.in_memory import InMemoryCache
from bookhub.infrastructure.cache.redis_cache import RedisCache
from bookhub.services.cache import Cache


def build_cache(settings: Settings) -> Cache:
    if settings.redis_url is None:
        return InMemoryCache()
    return RedisCache(Redis.from_url(settings.redis_url, decode_responses=True))
