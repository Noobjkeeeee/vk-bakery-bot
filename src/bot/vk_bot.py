import vk_api
import json
import logging
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id

from database.repository import DatabaseRepository
from bot.states import UserStateManager
from handlers.base import MessageHandler
from config import Config

logger = logging.getLogger(__name__)


class VKBakeryBot:
    def __init__(self, group_id, token):
        self.group_id = group_id
        self.token = token

        self.vk_session = vk_api.VkApi(token=token)
        self.vk = self.vk_session.get_api()
        self.longpoll = VkBotLongPoll(self.vk_session, group_id)

        self.db = DatabaseRepository(Config.DATABASE_URL)
        self.states = UserStateManager()
        self.message_handler = MessageHandler(self.db)

        logger.info(f"Бот инициализирован для группы {group_id}")

    def send_message(self, user_id, message, keyboard=None):
        """Отправка сообщения"""
        try:
            params = {
                'user_id': user_id,
                'message': message,
                'random_id': get_random_id(),
            }
            if keyboard:
                params['keyboard'] = keyboard

            self.vk.messages.send(**params)
            logger.debug(f"Сообщение отправлено пользователю {user_id}")
        except Exception as e:
            logger.error(f"Ошибка отправки: {e}")

    def handle_message(self, user_id, text, payload=None):
        """Обработка сообщения через обработчики"""
        try:
            current_state = self.states.get_state(user_id)

            response = self.message_handler.handle(
                user_id=user_id,
                message=text,
                payload=payload,
                current_state=current_state
            )

            if response.new_state:
                self.states.set_state(user_id, response.new_state)

            self.send_message(user_id, response.message, response.keyboard)

        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            self.send_message(user_id, "Произошла ошибка 😔")

    def run(self):
        """Запуск бота"""
        logger.info("Бот запущен и слушает сообщения...")

        for event in self.longpoll.listen():
            if event.type == VkBotEventType.MESSAGE_NEW:
                message = event.object.message
                user_id = message['from_id']
                text = message.get('text', '').strip()

                payload = None
                if 'payload' in message:
                    try:
                        payload = json.loads(message['payload'])
                    except:
                        logger.warning("Неверный формат payload")
                        pass

                logger.info(f"Получено сообщение от {user_id}: {text}")
                self.handle_message(user_id, text, payload)