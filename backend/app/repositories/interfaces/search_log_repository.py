from abc import ABC, abstractmethod


class SearchLogRepository(ABC):

    @abstractmethod
    def get(self, user_id, query: str):
        pass

    @abstractmethod
    def add(self, search_log):
        pass

    @abstractmethod
    def update(self, search_log):
        pass