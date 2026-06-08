from fastapi import HTTPException

from app.models.user import User
from app.repositories.implementations.postgres_recipe_repository import (
    PostgresRecipeRepository
)
from app.services.interaction_service import InteractionService
from app.services.preference_service import PreferenceService
from app.services.search_log_service import SearchLogService


class RecipeService:

    def __init__(self, db):
        self.db = db
        self.repo = PostgresRecipeRepository(db)
        self.interaction_service = InteractionService(db)
        self.preference_service = PreferenceService(db)
        self.search_log_service = SearchLogService(db)

    def list_recipes(self, page: int = 1, limit: int = 20):

        offset = (page - 1) * limit

        return self.repo.list_recipes(
            offset=offset,
            limit=limit
        )

    def search_recipes(
        self,
        query: str,
        current_user: User | None = None,
        limit: int = 20
    ):

        user_id = current_user.id if current_user else None

        self.search_log_service.log_search(
            query=query,
            user_id=user_id
        )

        if current_user:
            self.preference_service.update_from_search_query(
                user_id=current_user.id,
                query=query
            )

        return self.repo.search_by_name(
            query=query,
            limit=limit
        )

    def get_recipe_by_slug(
        self,
        slug: str,
        current_user: User | None = None
    ):

        recipe = self.repo.get_by_slug(slug)

        if not recipe:
            raise HTTPException(
                status_code=404,
                detail="Recipe not found"
            )

        if current_user:
            track_result = self.interaction_service.track_view(
                user_id=current_user.id,
                recipe_id=recipe.id
            )

            if track_result.get("tracked"):
                self.preference_service.update_from_recipe_view(
                    user_id=current_user.id,
                    recipe=recipe
                )

        return recipe

    def get_recipe_by_id(self, recipe_id: str):

        recipe = self.repo.get_by_id(recipe_id)

        if not recipe:
            raise HTTPException(
                status_code=404,
                detail="Recipe not found"
            )

        return recipe