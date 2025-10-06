import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    VK_GROUP_ID = int(os.getenv('VK_GROUP_ID', 0))
    VK_TOKEN = os.getenv('VK_TOKEN', '')

    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bakery.db')

    BOT_NAME = "Кондитерская Сладости-радости"
    WELCOME_MESSAGE = "🍰 Добро пожаловать в кондитерскую!"

    @classmethod
    def validate(cls):
        if not cls.VK_GROUP_ID:
            raise ValueError("VK_GROUP_ID не установлен")
        if not cls.VK_TOKEN:
            raise ValueError("VK_TOKEN не установлен")