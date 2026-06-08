from abc import ABC, abstractmethod


class UserPreferenceRepository(ABC):

    @abstractmethod
    def get(self, user_id: str, preference_type: str, preference_value: str):
        pass

    @abstractmethod
    def add(self, preference):
        pass

    @abstractmethod
    def update(self, preference):
        pass

    @abstractmethod
    def get_user_preferences(self, user_id: str):
        pass