# Chatbot Network Module

Сетевой модуль для чат-бота поддержки пользователей

## Быстрый запуск

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Доступные эндпоинты

- Главная: http://localhost:8000
- Health: http://localhost:8000/health  
- API: http://localhost:8000/api
- WebSocket: http://localhost:8000/ws-test
- Swagger: http://localhost:8000/docs

## Архитектура

- FastAPI веб-фреймворк
- Redis для сессий
- WebSocket поддержка
- Middleware для аутентификации и rate limiting
