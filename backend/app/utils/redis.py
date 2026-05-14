import json
import redis
from typing import Optional, Any
from app.config.settings import settings


class RedisClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.client = redis.from_url(settings.REDIS_URL)
        return cls._instance

    def get(self, key: str) -> Optional[Any]:
        value = self.client.get(key)
        if value:
            try:
                return json.loads(value.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                return value.decode('utf-8')
        return None

    def set(self, key: str, value: Any, expire: int = None) -> bool:
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        if expire:
            return self.client.set(key, value, ex=expire)
        return self.client.set(key, value)

    def delete(self, key: str) -> int:
        return self.client.delete(key)

    def delete_pattern(self, pattern: str) -> int:
        keys = self.client.keys(pattern)
        if keys:
            return self.client.delete(*keys)
        return 0

    def exists(self, key: str) -> bool:
        return self.client.exists(key) > 0

    def flush_all(self) -> None:
        self.client.flushall()


redis_client = RedisClient()