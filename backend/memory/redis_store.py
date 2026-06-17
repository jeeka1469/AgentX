import redis.asyncio as aioredis
import json
from ..config import settings

class RedisStore:
    def __init__(self):
        self.client = aioredis.from_url(settings.REDIS_URL)

    async def publish_event(self, task_id: str, event: dict):
        channel = f"task:{task_id}:events"
        await self.client.publish(channel, json.dumps(event))

    async def subscribe_events(self, task_id: str):
        channel = f"task:{task_id}:events"
        pubsub = self.client.pubsub()
        await pubsub.subscribe(channel)
        return pubsub

    async def set_task_status(self, task_id: str, status: str, ttl: int = 3600):
        key = f"task:{task_id}:status"
        await self.client.setex(key, ttl, status)

    async def get_task_status(self, task_id: str) -> str | None:
        key = f"task:{task_id}:status"
        val = await self.client.get(key)
        return val.decode() if val else None
