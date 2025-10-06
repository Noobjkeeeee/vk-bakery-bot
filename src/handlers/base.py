from dataclasses import dataclass
from typing import Optional, List, Dict
from database.repository import DatabaseRepository
from utils.helpers import create_keyboard

@dataclass
class BotResponse:
    """Ответ бота"""
    message: str
    keyboard: Optional[List] = None
    new_state: Optional[str] = None


class MessageHandler:
    """Основной обработчик сообщений"""

    def __init__(self, db_repo: DatabaseRepository):
        self.db_repo = db_repo
        from src.handlers.catalog import CatalogHandler
        from src.handlers.products import ProductHandler

        self.catalog_handler = CatalogHandler(db_repo)
        self.product_handler = ProductHandler(db_repo)

        self.commands = {
            'start': self._handle_start,
            'меню': self._handle_main_menu,
            'каталог': self._handle_catalog,
            'назад': self._handle_back,
            'контакты': self._handle_contacts,
            'доставка': self._handle_delivery,
            'о нас': self._handle_about
        }

    def handle(self, user_id: int, message: str, payload: Optional[Dict], current_state: str) -> BotResponse:
        """Обработка входящего сообщения"""
        message_lower = message.lower()

        if payload and 'command' in payload:
            return self._handle_payload(payload, current_state)

        if message_lower in self.commands:
            return self.commands[message_lower](user_id)

        if current_state == 'category':
            return self.catalog_handler.handle_category_products(message, current_state)
        elif current_state == 'product':
            return self.product_handler.handle_product_action(message, current_state)

        return self._handle_unknown(user_id)

    def _handle_payload(self, payload: Dict, current_state: str) -> BotResponse:
        """Обработка payload от кнопок"""
        command = payload.get('command')

        if command == 'main_menu':
            return self._handle_main_menu()
        elif command == 'catalog':
            return self.catalog_handler.show_categories()
        elif command.startswith('category_'):
            category_id = int(command.split('_')[1])
            return self.catalog_handler.show_category_products(category_id)
        elif command.startswith('product_'):
            product_id = int(command.split('_')[1])
            return self.product_handler.show_product(product_id)
        elif command == 'back_to_categories':
            return self.catalog_handler.show_categories()
        elif command == 'about':
            return self._handle_about()
        elif command == 'contacts':
            return self._handle_contacts()
        elif command == 'delivery':
            return self._handle_delivery()

        return self._handle_unknown()

    def _handle_start(self, user_id: int) -> BotResponse:
        """Обработка команды /start"""
        welcome_message = (
            "🍰 Добро пожаловать в кондитерскую 'Сладости-радости'! 🍪\n\n"
            "У нас вы найдете свежую выпечку и кондитерские изделия, "
            "приготовленные с любовью. Пожалуйста, выберите раздел ниже:"
        )


        keyboard = create_keyboard([
            [{"label": "🍰 Каталог", "payload": {"command": "catalog"}}],
            [{"label": "ℹ️ О нас", "payload": {"command": "about"}}]
        ])

        return BotResponse(
            message=welcome_message,
            keyboard=keyboard,
            new_state='main_menu'
        )

    def _handle_main_menu(self, user_id: int = None) -> BotResponse:
        """Показать главное меню"""
        message = "Главное меню:"

        keyboard = create_keyboard([
            [{"label": "🍰 Каталог", "payload": {"command": "catalog"}}],
            [{"label": "📞 Контакты", "payload": {"command": "contacts"}}],
            [{"label": "🚚 Доставка", "payload": {"command": "delivery"}}]
        ])

        return BotResponse(
            message=message,
            keyboard=keyboard,
            new_state='main_menu'
        )

    def _handle_catalog(self, user_id: int) -> BotResponse:
        """Показать каталог"""
        return self.catalog_handler.show_categories()

    def _handle_contacts(self, user_id: int = None) -> BotResponse:
        """Показать контакты"""
        message = (
            "📞 Наши контакты:\n\n"
            "📍 Адрес: г. Москва, ул. Сладкая, д. 15\n"
            "📱 Телефон: +7 (999) 123-45-67\n"
            "✉️ Email: sladosti-radosti@bakery.ru\n"
            "🕒 Время работы: 9:00 - 21:00 ежедневно\n\n"
            "Мы всегда рады вашим звонкам и сообщениям!"
        )

        return BotResponse(
            message=message,
            new_state='main_menu'
        )

    def _handle_delivery(self, user_id: int = None) -> BotResponse:
        """Показать информацию о доставке"""
        message = (
            "🚚 Условия доставки:\n\n"
            "• Бесплатная доставка при заказе от 2000 руб.\n"
            "• Стоимость доставки: 300 руб. (в пределах МКАД)\n"
            "• Время доставки: 2-3 часа\n"
            "• Минимальный заказ: 500 руб.\n\n"
            "📦 Также доступен самовывоз по адресу: г. Москва, ул. Сладкая, д. 15"
        )

        return BotResponse(
            message=message,
            new_state='main_menu'
        )

    def _handle_about(self, user_id: int = None) -> BotResponse:
        """Показать информацию о компании"""
        message = (
            "ℹ️ О нашей кондитерской:\n\n"
            "'Сладости-радости' - это семейная кондитерская, где мы создаем "
            "вкуснейшие десерты с любовью и вниманием к деталям.\n\n"
            "Мы используем только натуральные ингредиенты и традиционные "
            "рецепты, чтобы порадовать вас настоящим вкусом домашней выпечки!"
        )

        return BotResponse(
            message=message,
            new_state='main_menu'
        )

    def _handle_back(self, user_id: int) -> BotResponse:
        """Обработка команды 'назад'"""
        return self._handle_main_menu(user_id)

    def _handle_unknown(self, user_id: int = None) -> BotResponse:
        """Обработка неизвестной команды"""
        return BotResponse(
            message="Извините, я не понял вашу команду. Используйте кнопки для навигации.",
            new_state='main_menu'
        )