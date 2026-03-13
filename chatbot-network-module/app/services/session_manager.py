import redis.asyncio as redis
import os
import json
from typing import Optional, Dict, Any
from datetime import datetime

class SessionManager:
    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.redis = redis.from_url(redis_url)
        self.session_ttl = 86400  # 24 часа

    async def get_or_create_session(self, user_id: str) -> Dict[str, Any]:
        key = f"session:{user_id}"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        else:
            new_session = {
                "user_id": user_id,
                "context": {},
                "history": [],
                "created_at": datetime.utcnow().isoformat()
            }
            await self.redis.setex(key, self.session_ttl, json.dumps(new_session))
            return new_session

    async def update_session(self, session: Dict[str, Any]):
        key = f"session:{session['user_id']}"
        await self.redis.setex(key, self.session_ttl, json.dumps(session))

    async def is_duplicate(self, user_id: str, msg_id: str) -> bool:
        # Храним обработанные message_id в множестве с истечением через час
        key = f"processed:{user_id}"
        added = await self.redis.sadd(key, msg_id)
        await self.redis.expire(key, 3600)
        # Если элемент уже был, sadd вернёт 0, значит дубликат
        return added == 0