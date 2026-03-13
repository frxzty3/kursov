from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routers import messages, websocket, health
from app.middleware.auth import AuthenticationMiddleware
from app.middleware.ratelimit import RateLimitMiddleware

app = FastAPI(
    title="Chatbot Network Module",
    description="Сетевой модуль для чат-бота поддержки пользователей",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Пользовательские middleware
app.add_middleware(AuthenticationMiddleware)
app.add_middleware(RateLimitMiddleware)

# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Подключаем роутеры
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(messages.router, prefix="/api/v1", tags=["Messages"])
app.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")

@app.get("/health")
async def health_page():
    return FileResponse("app/static/health.html")

@app.get("/api")
async def api_page():
    return FileResponse("app/static/api.html")

@app.get("/ws-test")
async def websocket_test_page():
    return FileResponse("app/static/websocket.html")