from app.services.session_manager import SessionManager
from app.services.message_router import MessageRouter

# Функции для внедрения зависимостей (Depends)
async def get_session_manager() -> SessionManager:
    return SessionManager()

async def get_message_router() -> MessageRouter:
    return MessageRouter()