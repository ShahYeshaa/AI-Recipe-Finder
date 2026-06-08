from datetime import datetime, timezone

from app.models.search_log import SearchLog
from app.repositories.implementations.postgres_search_log_repository import (
    PostgresSearchLogRepository
)

class SearchLogService:

    def __init__(self, db):
        self.db = db
        self.repo = PostgresSearchLogRepository(db)

    def normalize_query(self, query: str) -> str:
        return query.strip().lower()

    def log_search(self, query: str, user_id=None):

        normalized_query = self.normalize_query(query)

        if not normalized_query:
            return {
                "logged": False,
                "reason": "empty_query"
            }

        now = datetime.now(timezone.utc)

        search_log = self.repo.get(
            user_id=user_id,
            query=normalized_query
        )

        if not search_log:
            search_log = SearchLog(
                user_id=user_id,
                query=normalized_query,
                search_count=1,
                first_searched_at=now,
                last_searched_at=now
            )

            self.repo.add(search_log)

            return {
                "logged": True,
                "action": "created",
                "query": normalized_query,
                "search_count": search_log.search_count
            }

        search_log.search_count += 1
        search_log.last_searched_at = now

        self.repo.update(search_log)

        return {
            "logged": True,
            "action": "updated",
            "query": normalized_query,
            "search_count": search_log.search_count
        }