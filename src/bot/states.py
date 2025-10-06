class UserStateManager:
    def __init__(self):
        self.states = {}

    def get_state(self, user_id):
        return self.states.get(user_id, 'start')

    def set_state(self, user_id, state):
        self.states[user_id] = state