from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from app.services.session_manager import SessionManager
from app.services.message_router import MessageRouter
from app.dependencies import get_session_manager, get_message_router

router = APIRouter()

class IncomingMessage(BaseModel):
    user_id: str = Field(..., description="Уникальный идентификатор пользователя")
    message_id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))
    text: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    attachments: Optional[List[dict]] = None

class OutgoingMessage(BaseModel):
    user_id: str
    message_id: str
    text: str
    timestamp: str
    suggestions: Optional[List[str]] = None

@router.post("/message", response_model=OutgoingMessage)
async def handle_message(
    msg: IncomingMessage,
    request: Request,
    session_manager: SessionManager = Depends(get_session_manager),
    message_router: MessageRouter = Depends(get_message_router)
):
    """Обрабатывает входящее сообщение через REST API."""
    # Дедупликация
    is_dup = await session_manager.is_duplicate(msg.user_id, msg.message_id)
    if is_dup:
        raise HTTPException(status_code=409, detail="Duplicate message")

    # Получаем или создаём сессию
    session = await session_manager.get_or_create_session(msg.user_id)

    # Маршрутизация сообщения к логике
    response_text = await message_router.route(session, msg)

    # Обновляем сессию (сохраняем историю)
    session["history"].append({
        "role": "user",
        "text": msg.text,
        "timestamp": msg.timestamp
    })
    session["history"].append({
        "role": "bot",
        "text": response_text,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })
    # Ограничим историю последними 20 сообщениями
    if len(session["history"]) > 20:
        session["history"] = session["history"][-20:]
    await session_manager.update_session(session)

    return OutgoingMessage(
        user_id=msg.user_id,
        message_id=str(uuid.uuid4()),
        text=response_text,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )