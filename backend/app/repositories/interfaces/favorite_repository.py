from abc import ABC, abstractmethod


class FavoriteRepository(ABC):

    @abstractmethod
    def get(self, user_id: str, recipe_id: str):
        pass

    @abstractmethod
    def add(self, favorite):
        pass

    @abstractmethod
    def delete(self, favorite):
        pass

    @abstractmethod
    def get_user_favorites(self, user_id: str):
        pass