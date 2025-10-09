import logging
from typing import Dict, Optional
from sqlalchemy.orm import sessionmaker
from database.models import UserState, Base
from database.repository import DatabaseRepository

logger = logging.getLogger(__name__)


class UserStateManager:
    """Менеджер состояний с сохранением в БД и логикой переходов"""
    def __init__(self, db_repo: DatabaseRepository):
        self.db_repo = db_repo
        self.Session = sessionmaker(bind=self.db_repo.engine)

        self.transitions = {
            'start': {'start': 'main_menu', 'меню': 'main_menu'},
            'main_menu': {
                'catalog': 'catalog',
                'contacts': 'main_menu',
                'delivery': 'main_menu',
                'about': 'main_menu',
            },
            'catalog': {
                'main_menu': 'main_menu',
                'category_*': 'category',
            },
            'category': {
                'catalog': 'catalog',
                'main_menu': 'main_menu',
                'product_*': 'product',
            },
            'product': {
                'category_*': 'category',
                'catalog': 'catalog',
                'main_menu': 'main_menu',
                'contacts': 'product',
            }
        }

    def get_state(self, user_id: int) -> str:
        """Получить состояние пользователя из БД"""
        try:
            session = self.Session()
            user_state = session.query(UserState).filter(UserState.user_id == user_id).first()

            if user_state:
                state = user_state.state
            else:
                state = 'start'
                new_state = UserState(user_id=user_id, state=state)
                session.add(new_state)
                session.commit()
                logger.debug(f"Создано начальное состояние для пользователя {user_id}")

            session.close()
            return state

        except Exception as e:
            logger.error(f"Ошибка получения состояния: {e}")
            return 'start'

    def set_state(self, user_id: int, state: str) -> None:
        """Установить состояние пользователя в БД"""
        try:
            session = self.Session()
            user_state = session.query(UserState).filter(UserState.user_id == user_id).first()

            if user_state:
                user_state.state = state
            else:
                user_state = UserState(user_id=user_id, state=state)
                session.add(user_state)

            session.commit()
            session.close()
            logger.debug(f"Установлено состояние для {user_id}: {state}")

        except Exception as e:
            logger.error(f"Ошибка установки состояния: {e}")

    def process_command(self, user_id: int, command: str) -> str:
        """Обработать команду и вернуть новое состояние"""
        current_state = self.get_state(user_id)
        next_state = self._calculate_next_state(current_state, command)

        if next_state != current_state:
            self.set_state(user_id, next_state)
            logger.info(f"Переход: {user_id} {current_state} -> {next_state} (команда: {command})")

        return next_state

    def _calculate_next_state(self, current_state: str, command: str) -> str:
        state_transitions = self.transitions.get(current_state, {})

        if command in state_transitions:
            return state_transitions[command]

        for pattern, next_state in state_transitions.items():
            if pattern.endswith('*') and command.startswith(pattern[:-1]):
                return next_state

        return current_state

    def reset_state(self, user_id: int) -> None:
        self.set_state(user_id, 'start')

    def get_all_states(self) -> Dict[int, str]:
        try:
            session = self.Session()
            states = session.query(UserState).all()
            result = {state.user_id: state.state for state in states}
            session.close()
            return result
        except Exception as e:
            logger.error(f"Ошибка получения всех состояний: {e}")
            return {}