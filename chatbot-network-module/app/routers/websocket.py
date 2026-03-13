from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.services.session_manager import SessionManager
from app.services.message_router import MessageRouter
from app.dependencies import get_session_manager, get_message_router
import json
from datetime import datetime
import uuid

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str):
        self.active_connections.pop(user_id, None)

    async def send_message(self, message: dict, user_id: str):
        websocket = self.active_connections.get(user_id)
        if websocket:
            await websocket.send_json(message)

manager = ConnectionManager()

@router.websocket("/chat/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    session_manager: SessionManager = Depends(get_session_manager),
    message_router: MessageRouter = Depends(get_message_router)
):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            # Ожидаем формат: {"text": "..."}
            text = message_data.get("text", "")
            if not text:
                await websocket.send_json({"error": "No text field"})
                continue

            # Дедупликация (упрощённо – можно использовать message_id из данных)
            msg_id = message_data.get("message_id", str(uuid.uuid4()))
            is_dup = await session_manager.is_duplicate(user_id, msg_id)
            if is_dup:
                await websocket.send_json({"error": "Duplicate message"})
                continue

            # Получаем сессию
            session = await session_manager.get_or_create_session(user_id)

            # Маршрутизация
            response_text = await message_router.route(session, {"text": text, "user_id": user_id})

            # Сохраняем в историю
            session["history"].append({
                "role": "user",
                "text": text,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
            session["history"].append({
                "role": "bot",
                "text": response_text,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
            if len(session["history"]) > 20:
                session["history"] = session["history"][-20:]
            await session_manager.update_session(session)

            # Отправляем ответ
            await websocket.send_json({
                "message_id": str(uuid.uuid4()),
                "text": response_text,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })

    except WebSocketDisconnect:
        manager.disconnect(user_id)