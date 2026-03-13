from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import os

API_KEYS = set(os.getenv("API_KEYS", "secret-key-123").split(","))

class AuthenticationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Пропускаем health check и корневой эндпоинт без аутентификации
        if request.url.path in ("/health", "/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

        token = auth_header[7:]  # после "Bearer "
        if token not in API_KEYS:
            raise HTTPException(status_code=403, detail="Invalid API key")

        return await call_next(request)