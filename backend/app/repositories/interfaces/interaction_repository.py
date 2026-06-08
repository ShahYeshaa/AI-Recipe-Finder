from abc import ABC, abstractmethod


class InteractionRepository(ABC):

    @abstractmethod
    def get(self, user_id: str, recipe_id: str):
        pass

    @abstractmethod
    def add(self, interaction):
        pass

    @abstractmethod
    def update(self, interaction):
        pass