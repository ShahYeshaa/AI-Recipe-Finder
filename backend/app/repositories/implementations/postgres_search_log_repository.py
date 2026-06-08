from sqlalchemy.orm import Session

from app.models.search_log import SearchLog


class PostgresSearchLogRepository:

    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id, query: str):
        return (
            self.db.query(SearchLog)
            .filter(
                SearchLog.user_id == user_id,
                SearchLog.query == query
            )
            .first()
        )

    def add(self, search_log: SearchLog):
        self.db.add(search_log)
        self.db.commit()
        self.db.refresh(search_log)
        return search_log

    def update(self, search_log: SearchLog):
        self.db.commit()
        self.db.refresh(search_log)
        return search_log