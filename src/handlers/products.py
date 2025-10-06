from database.repository import DatabaseRepository
from utils.helpers import create_keyboard
from handlers.base import BotResponse


class ProductHandler:
    """Обработчик для работы с товарами"""
    def __init__(self, db_repo: DatabaseRepository):
        self.db_repo = db_repo

    def show_product(self, product_id: int) -> BotResponse:
        product = self.db_repo.get_product_by_id(product_id)

        if not product:
            return BotResponse(
                message="Товар не найден.",
                new_state='catalog'
            )

        message = f"🎂 {product.name}\n\n"
        message += f"📝 Описание: {product.description}\n"
        message += f"💰 Цена: {product.price:.2f} руб.\n"
        message += f"📂 Категория: {product.category.name}\n\n"

        if product.image_url:
            message += "🖼️ Фотография товара приложена\n"

        message += "Для заказа свяжитесь с нами через раздел 'Контакты'"

        keyboard = create_keyboard([
            [{"label": "⬅️ Назад к категории", "payload": {"command": f"category_{product.category.id}"}}],
            [
                {"label": "🍰 К категориям", "payload": {"command": "catalog"}},
                {"label": "🏠 Главное меню", "payload": {"command": "main_menu"}}
            ],
            [{"label": "📞 Контакты", "payload": {"command": "contacts"}}]
        ])

        return BotResponse(
            message=message,
            keyboard=keyboard,
            new_state='product'
        )

    def handle_product_action(self, message: str, current_state: str) -> BotResponse:
        """Обработка действий с товаром"""
        message_lower = message.lower()

        if any(word in message_lower for word in ['заказ', 'купить', 'приобрести', 'доставка']):
            return BotResponse(
                message=(
                    "Для оформления заказа свяжитесь с нами:\n\n"
                    "📞 Телефон: +7 (999) 123-45-67\n"
                    "📱 WhatsApp: +7 (999) 123-45-67\n"
                    "✉️ Email: sladosti-radosti@bakery.ru\n\n"
                    "Мы ответим в ближайшее время!"
                ),
                new_state=current_state
            )
        elif any(word in message_lower for word in ['цена', 'стоимость']):
            return BotResponse(
                message="Актуальные цены указаны в описании каждого товара.",
                new_state=current_state
            )
        else:
            return BotResponse(
                message=(
                    "Используйте кнопки для навигации или напишите:\n"
                    "• 'заказ' - для информации о заказе\n"
                    "• 'цена' - для информации о ценах\n"
                    "• 'контакты' - для связи с нами"
                ),
                new_state=current_state
            )