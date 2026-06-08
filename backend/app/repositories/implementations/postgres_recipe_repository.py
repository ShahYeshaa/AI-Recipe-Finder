from sqlalchemy.orm import Session

from app.models.recipe import Recipe


class PostgresRecipeRepository:

    def __init__(self, db: Session):
        self.db = db

    def list_recipes(self, offset: int = 0, limit: int = 20):
        return (
            self.db.query(Recipe)
            .offset(offset)
            .limit(limit)
            .all()
        )

    def search_by_name(self, query: str, limit: int = 20):
        return (
            self.db.query(Recipe)
            .filter(
                Recipe.recipe_name.ilike(f"%{query}%")
            )
            .limit(limit)
            .all()
        )

    def get_by_slug(self, slug: str):
        return (
            self.db.query(Recipe)
            .filter(Recipe.slug == slug)
            .first()
        )

    def get_by_id(self, recipe_id: str):
        return (
            self.db.query(Recipe)
            .filter(Recipe.id == recipe_id)
            .first()
        )