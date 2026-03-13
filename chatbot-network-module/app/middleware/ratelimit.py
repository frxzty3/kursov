from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import time
from collections import defaultdict
import os

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.max_requests = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
        self.window = int(os.getenv("RATE_LIMIT_WINDOW", 60))
        self.requests = defaultdict(list)   # IP -> [timestamps]

    async def dispatch(self, request: Request, call_next):
        # Не ограничиваем health и корень
        if request.url.path in ("/health", "/"):
            return await call_next(request)

        client_ip = request.client.host
        now = time.time()
        # Очищаем старые записи
        self.requests[client_ip] = [t for t in self.requests[client_ip] if t > now - self.window]

        if len(self.requests[client_ip]) >= self.max_requests:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again later.")

        self.requests[client_ip].append(now)
        return await call_next(request)