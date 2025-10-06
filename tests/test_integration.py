import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.database.repository import DatabaseRepository
from src.handlers.base import MessageHandler


class TestIntegration(unittest.TestCase):

    def setUp(self):
        self.db = DatabaseRepository('sqlite:///:memory:')
        self.handler = MessageHandler(self.db)

    def test_full_user_flow(self):
        response = self.handler.handle(111, "start", None, "start")
        self.assertEqual(response.new_state, 'main_menu')

        response = self.handler.handle(111, "", {"command": "catalog"}, "main_menu")
        self.assertEqual(response.new_state, 'catalog')

        response = self.handler.handle(111, "", {"command": "category_1"}, "catalog")
        self.assertEqual(response.new_state, 'category')


if __name__ == '__main__':
    unittest.main()