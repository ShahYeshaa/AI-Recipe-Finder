from sqlalchemy.orm import Session

from app.models.favorite import Favorite
from app.models.recipe import Recipe


class PostgresFavoriteRepository:

    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: str, recipe_id: str):
        return (
            self.db.query(Favorite)
            .filter(
                Favorite.user_id == user_id,
                Favorite.recipe_id == recipe_id
            )
            .first()
        )

    def add(self, favorite: Favorite):
        self.db.add(favorite)
        self.db.commit()
        self.db.refresh(favorite)
        return favorite

    def delete(self, favorite: Favorite):
        self.db.delete(favorite)
        self.db.commit()

    def get_user_favorites(self, user_id: str):
        return (
            self.db.query(Favorite)
            .join(Recipe)
            .filter(Favorite.user_id == user_id)
            .all()
        )