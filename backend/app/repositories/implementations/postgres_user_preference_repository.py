from sqlalchemy.orm import Session

from app.models.user_preference import UserPreference


class PostgresUserPreferenceRepository:

    def __init__(self, db: Session):
        self.db = db

    def get(
        self,
        user_id: str,
        preference_type: str,
        preference_value: str
    ):
        return (
            self.db.query(UserPreference)
            .filter(
                UserPreference.user_id == user_id,
                UserPreference.preference_type == preference_type,
                UserPreference.preference_value == preference_value
            )
            .first()
        )

    def add(self, preference: UserPreference):
        self.db.add(preference)
        self.db.commit()
        self.db.refresh(preference)
        return preference

    def update(self, preference: UserPreference):
        self.db.commit()
        self.db.refresh(preference)
        return preference

    def get_user_preferences(self, user_id: str):
        return (
            self.db.query(UserPreference)
            .filter(UserPreference.user_id == user_id)
            .order_by(UserPreference.score.desc())
            .all()
        )