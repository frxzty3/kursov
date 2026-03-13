import random
from datetime import datetime

class MessageRouter:
    """Простая rule-based маршрутизация и логика ответов."""
    async def route(self, session: dict, message) -> str:
        text = message.get("text", "").lower()
        user_id = message.get("user_id", "")

        # Приветствие
        if any(word in text for word in ["привет", "здравствуй", "добрый день", "hello"]):
            return f"Здравствуйте! Чем я могу вам помочь?"

        # Вопрос о времени
        if "время" in text or "time" in text:
            now = datetime.now().strftime("%H:%M")
            return f"Сейчас {now} по московскому времени."

        # Вопрос о погоде (заглушка)
        if "погода" in text or "weather" in text:
            return "К сожалению, я пока не умею запрашивать погоду. Но могу предложить: посмотрите на улице! 😊"

        # Прощание
        if any(word in text for word in ["пока", "до свидания", "goodbye"]):
            return "До свидания! Буду рад помочь снова."

        # Запрос поддержки
        if "помощь" in text or "help" in text or "поддержка" in text:
            return "Я здесь, чтобы помочь! Задайте ваш вопрос, и я постараюсь на него ответить. Если я не справлюсь, запрос будет передан оператору (это просто демонстрация)."

        # Ответ по умолчанию
        return "Извините, я ещё не научился отвечать на такие вопросы. Попробуйте переформулировать или обратиться к оператору."