import logging
from bot.vk_bot import VKBakeryBot
from config import Config
from utils.logger import setup_logging


def main():
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        Config.validate()

        bot = VKBakeryBot(Config.VK_GROUP_ID, Config.VK_TOKEN)
        logger.info("Бот запущен")
        bot.run()

    except Exception as e:
        logger.error(f"Ошибка запуска: {e}")


if __name__ == '__main__':
    main()