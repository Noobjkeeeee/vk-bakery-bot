import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.bot.states import UserStateManager
from src.database.repository import DatabaseRepository
from src.handlers.base import MessageHandler


class TestBot(unittest.TestCase):

    def setUp(self):
        self.state_manager = UserStateManager()
        self.db = DatabaseRepository('sqlite:///:memory:')
        self.handler = MessageHandler(self.db)

    def test_state_manager(self):
        manager = UserStateManager()
        manager.set_state(123, 'test')
        self.assertEqual(manager.get_state(123), 'test')
        self.assertEqual(manager.get_state(999), 'start')

    def test_database_categories(self):
        categories = self.db.get_all_categories()
        self.assertEqual(len(categories), 4)
        self.assertEqual(categories[0].name, "Торты")

    def test_database_products(self):
        products = self.db.get_products_by_category(1)
        self.assertGreaterEqual(len(products), 2)
        self.assertEqual(products[0].category_id, 1)

    def test_start_command(self):
        response = self.handler._handle_start(123)
        self.assertIn("Добро пожаловать", response.message)
        self.assertEqual(response.new_state, 'main_menu')
        self.assertIsNotNone(response.keyboard)


if __name__ == '__main__':
    unittest.main()