from fastapi import APIRouter
import redis.asyncio as redis
import os

router = APIRouter()

@router.get("")
async def health_check():
    """Проверка состояния сервиса и его зависимостей (Redis)."""
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.from_url(redis_url)
    try:
        await redis_client.ping()
        redis_ok = True
    except Exception:
        redis_ok = False
    finally:
        await redis_client.close()

    status = "healthy" if redis_ok else "degraded"
    return {
        "status": status,
        "redis": "connected" if redis_ok else "disconnected"
    }