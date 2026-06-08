# from app.models.favorite import Favorite
# from app.models.recipe import Recipe
# from app.models.user import User
# from app.repositories.implementations.postgres_favorite_repository import PostgresFavoriteRepository
# from fastapi import HTTPException

# class FavoriteService:

#     def __init__(self, db):
#         self.repo = PostgresFavoriteRepository(db)
#         self.db = db

#     # =========================
#     # INTERNAL HELPERS
#     # =========================
#     def _get_user(self, user_id:str):
#         user = self.db.query(User).filter(User.id == user_id).first()
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#         return user

#     def _get_recipe_by_slug(self, slug: str):
#         recipe = (
#             self.db.query(Recipe)
#             .filter(Recipe.slug == slug)
#             .first()
#         )

#         if not recipe:
#             raise HTTPException(status_code=404, detail="Recipe not found")

#         return recipe

#     def _get_favorite(self, user_id: str, recipe_id: str):
#         return self.repo.get(user_id, recipe_id)

#     # =========================
#     # USER FUNCTIONALITY
#     # =========================
#     def toggle_favorite(self, user, recipe_slug: str):

#         recipe = self._get_recipe_by_slug(recipe_slug)

#         existing = self._get_favorite(user.id, recipe.id)

#         if existing:
#             self.repo.delete(existing)
#             return {
#                 "message": "Removed from favorites",
#                 "action": "removed"
#             }

#         favorite = Favorite(
#             user_id=user.id,
#             recipe_id=recipe.id
#         )

#         self.repo.add(favorite)

#         return {
#             "message": "Added to favorites",
#             "action": "added"
#         }
    
#     def get_favorites(self, user):

#         favs = self.repo.get_user_favorites(user.id)

#         return [
#             {
#                 "recipe_id": str(f.recipe.id),
#                 "recipe_name": f.recipe.recipe_name,
#                 "slug": f.recipe.slug,
#                 "cuisine": f.recipe.cuisine
#             }
#             for f in favs
#         ]
    
#     # =========================
#     # ADMIN FUNCTIONALITY
#     # =========================

#     def admin_add_favorite(self, user, slug):

#         self._get_user(user.id)
#         recipe = self._get_recipe_by_slug(slug)

#         existing = self._get_favorite(user.id, recipe.id)
#         if existing:
#             raise HTTPException(status_code=400, detail="Already in favorites")

#         fav = Favorite(user_id=user.id, recipe_id=recipe.id)
#         self.repo.add(fav)

#         return {"message": "Favorite added by admin"}


#     # def remove_favorite(self, user, recipe_slug: str):

#     #     recipe = self._get_recipe_by_slug(recipe_slug)

#     #     existing = self._get_favorite(user.id, recipe.id)

#     #     if not existing:
#     #         raise ValueError("Recipe not in favorites")

#     #     self.repo.delete(existing)

#     #     return {
#     #         "message": "Removed from favorites"
#     #     }
    
#     # def admin_remove_favorite(self, user, recipe_slug: str):

#     #     recipe = self._get_recipe_by_slug(recipe_slug)

#     #     existing = self._get_favorite(user.id, recipe.id)

#     #     if not existing:
#     #         raise ValueError("Recipe not in favorites")

#     #     self.repo.delete(existing)

#     #     return {
#     #         "message": "Favorite removed by admin"
#     #     }

#     def admin_remove_favorite(self, user, slug):

#         self._get_user(user.id)
#         recipe = self._get_recipe_by_slug(slug)

#         existing = self._get_favorite(user.id, recipe.id)

#         if not existing:
#             raise HTTPException(status_code=404, detail="Recipe not in favorites")

#         self.repo.delete(existing)

#         return {"message": "Favorite removed by admin"}

# ------------------------------------------------------------------------------------------

from app.models.favorite import Favorite
from app.models.recipe import Recipe
from app.models.user import User
from app.repositories.implementations.postgres_favorite_repository import (
    PostgresFavoriteRepository
)
from app.services.preference_service import PreferenceService
from fastapi import HTTPException


class FavoriteService:

    def __init__(self, db):
        self.repo = PostgresFavoriteRepository(db)
        self.preference_service = PreferenceService(db)
        self.db = db

    # =========================
    # INTERNAL HELPERS
    # =========================
    def _get_user(self, user_id: str):
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return user

    def _get_recipe_by_slug(self, slug: str):
        recipe = (
            self.db.query(Recipe)
            .filter(Recipe.slug == slug)
            .first()
        )

        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")

        return recipe

    def _get_favorite(self, user_id: str, recipe_id: str):
        return self.repo.get(user_id, recipe_id)

    # =========================
    # USER FUNCTIONALITY
    # =========================
    def toggle_favorite(self, user, recipe_slug: str):

        recipe = self._get_recipe_by_slug(recipe_slug)

        existing = self._get_favorite(user.id, recipe.id)

        if existing:
            self.repo.delete(existing)

            self.preference_service.update_from_favorite_removed(
                user_id=user.id,
                recipe=recipe
            )

            return {
                "message": "Removed from favorites",
                "action": "removed"
            }

        favorite = Favorite(
            user_id=user.id,
            recipe_id=recipe.id
        )

        self.repo.add(favorite)

        self.preference_service.update_from_favorite_added(
            user_id=user.id,
            recipe=recipe
        )

        return {
            "message": "Added to favorites",
            "action": "added"
        }

    def get_favorites(self, user):

        favs = self.repo.get_user_favorites(user.id)

        return [
            {
                "recipe_id": str(f.recipe.id),
                "recipe_name": f.recipe.recipe_name,
                "slug": f.recipe.slug,
                "cuisine": f.recipe.cuisine
            }
            for f in favs
        ]

    # =========================
    # ADMIN FUNCTIONALITY
    # =========================
    def admin_add_favorite(self, user, slug):

        self._get_user(user.id)

        recipe = self._get_recipe_by_slug(slug)

        existing = self._get_favorite(user.id, recipe.id)

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Already in favorites"
            )

        favorite = Favorite(
            user_id=user.id,
            recipe_id=recipe.id
        )

        self.repo.add(favorite)

        self.preference_service.update_from_favorite_added(
            user_id=user.id,
            recipe=recipe
        )

        return {
            "message": "Favorite added by admin"
        }

    def admin_remove_favorite(self, user, slug):

        self._get_user(user.id)

        recipe = self._get_recipe_by_slug(slug)

        existing = self._get_favorite(user.id, recipe.id)

        if not existing:
            raise HTTPException(
                status_code=404,
                detail="Recipe not in favorites"
            )

        self.repo.delete(existing)

        self.preference_service.update_from_favorite_removed(
            user_id=user.id,
            recipe=recipe
        )

        return {
            "message": "Favorite removed by admin"
        }