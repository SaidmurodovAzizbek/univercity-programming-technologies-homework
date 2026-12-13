from datetime import timedelta

from redis import Redis


class RedisCache:
    def __init__(self, client: Redis, namespace: str = "bookhub") -> None:
        self._client = client
        self._namespace = namespace

    def get(self, key: str) -> str | None:
        value = self._client.get(self._key(key))
        if value is None:
            return None
        return value.decode() if isinstance(value, bytes) else str(value)

    def set(self, key: str, value: str, ttl: timedelta) -> None:
        self._client.set(self._key(key), value, ex=ttl)

    def delete(self, key: str) -> None:
        self._client.delete(self._key(key))

    def _key(self, key: str) -> str:
        return f"{self._namespace}:{key}"
