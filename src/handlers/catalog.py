from database.repository import DatabaseRepository
from utils.helpers import create_keyboard
from handlers.base import BotResponse


class CatalogHandler:
    """Обработчик для работы с каталогом товаров"""

    def __init__(self, db_repo: DatabaseRepository):
        self.db_repo = db_repo

    def show_categories(self) -> BotResponse:
        """Показать список категорий"""
        categories = self.db_repo.get_all_categories()

        if not categories:
            return BotResponse(
                message="Категории временно недоступны. Пожалуйста, попробуйте позже.",
                new_state='main_menu'
            )

        message = "🍰 Выберите категорию:\n\n"

        buttons = []
        for category in categories:
            message += f"• {category.name}\n"
            buttons.append([{
                "label": f"🍰 {category.name}",
                "payload": {"command": f"category_{category.id}"}
            }])

        buttons.append([{
            "label": "⬅️ Назад",
            "payload": {"command": "main_menu"}
        }])

        keyboard = create_keyboard(buttons)

        return BotResponse(
            message=message,
            keyboard=keyboard,
            new_state='catalog'
        )

    def show_category_products(self, category_id: int) -> BotResponse:
        """Показать товары в категории"""
        category = self.db_repo.get_category_by_id(category_id)
        if not category:
            return BotResponse(
                message="Категория не найдена.",
                new_state='catalog'
            )

        products = self.db_repo.get_products_by_category(category_id)

        message = f"🎂 {category.name}\n"
        if category.description:
            message += f"{category.description}\n\n"
        else:
            message += "\n"

        buttons = []
        if not products:
            message += "Товары в этой категории временно отсутствуют."
        else:
            message += "Доступные товары:\n\n"
            for product in products:
                message += f"• {product.name} - {product.price:.2f} руб.\n"
                buttons.append([{
                    "label": f"📦 {product.name}",
                    "payload": {"command": f"product_{product.id}"}
                }])

        buttons.append([
            {"label": "⬅️ К категориям", "payload": {"command": "catalog"}},
            {"label": "🏠 Главное меню", "payload": {"command": "main_menu"}}
        ])

        keyboard = create_keyboard(buttons)

        return BotResponse(
            message=message,
            keyboard=keyboard,
            new_state='category'
        )

    def handle_category_products(self, message: str, current_state: str) -> BotResponse:
        """Обработка сообщений в состоянии просмотра категории"""
        return BotResponse(
            message="Используйте кнопки для просмотра товаров или вернитесь к категориям.",
            new_state=current_state
        )