from app.models.recipe import Recipe
from app.models.user_preference import UserPreference
from app.repositories.implementations.postgres_user_preference_repository import (
    PostgresUserPreferenceRepository
)


class PreferenceService:

    VIEW_WEIGHT = 1
    SEARCH_WEIGHT = 3
    FAVORITE_WEIGHT = 10
    FAVORITE_REMOVE_WEIGHT = -5

    def __init__(self, db):
        self.db = db
        self.repo = PostgresUserPreferenceRepository(db)

    def add_score(
        self,
        user_id: str,
        preference_type: str,
        preference_value: str,
        score_delta: float
    ):

        if not user_id:
            return None

        if not preference_value:
            return None

        preference_value = str(preference_value).strip().lower()

        if not preference_value:
            return None

        preference = self.repo.get(
            user_id=user_id,
            preference_type=preference_type,
            preference_value=preference_value
        )

        if not preference:
            preference = UserPreference(
                user_id=user_id,
                preference_type=preference_type,
                preference_value=preference_value,
                score=max(score_delta, 0)
            )

            return self.repo.add(preference)

        preference.score = max(
            preference.score + score_delta,
            0
        )

        return self.repo.update(preference)

    def update_from_recipe_view(
        self,
        user_id: str,
        recipe: Recipe
    ):
        return self._update_from_recipe(
            user_id=user_id,
            recipe=recipe,
            weight=self.VIEW_WEIGHT
        )

    def update_from_favorite_added(
        self,
        user_id: str,
        recipe: Recipe
    ):
        return self._update_from_recipe(
            user_id=user_id,
            recipe=recipe,
            weight=self.FAVORITE_WEIGHT
        )

    def update_from_favorite_removed(
        self,
        user_id: str,
        recipe: Recipe
    ):
        return self._update_from_recipe(
            user_id=user_id,
            recipe=recipe,
            weight=self.FAVORITE_REMOVE_WEIGHT
        )

    def update_from_search_query(
        self,
        user_id: str,
        query: str
    ):

        if not user_id:
            return []

        query = query.strip().lower()

        if not query:
            return []

        updated = []

        words = [
            word.strip()
            for word in query.replace(",", " ").split()
            if word.strip()
        ]

        updated.append(
            self.add_score(
                user_id=user_id,
                preference_type="intent",
                preference_value=query,
                score_delta=self.SEARCH_WEIGHT
            )
        )

        for word in words:
            updated.append(
                self.add_score(
                    user_id=user_id,
                    preference_type="ingredient",
                    preference_value=word,
                    score_delta=1
                )
            )

        return updated

    def get_user_preferences(self, user_id: str):
        preferences = self.repo.get_user_preferences(user_id)

        return [
            {
                "type": pref.preference_type,
                "value": pref.preference_value,
                "score": pref.score
            }
            for pref in preferences
        ]

    def _update_from_recipe(
        self,
        user_id: str,
        recipe: Recipe,
        weight: float
    ):

        if not user_id or not recipe:
            return []

        updated = []

        updated.append(
            self.add_score(
                user_id=user_id,
                preference_type="cuisine",
                preference_value=recipe.cuisine,
                score_delta=weight
            )
        )

        updated.append(
            self.add_score(
                user_id=user_id,
                preference_type="meal_type",
                preference_value=recipe.meal_type,
                score_delta=weight
            )
        )

        updated.append(
            self.add_score(
                user_id=user_id,
                preference_type="difficulty",
                preference_value=recipe.difficulty,
                score_delta=weight
            )
        )

        for ingredient in recipe.normalized_ingredients or []:
            updated.append(
                self.add_score(
                    user_id=user_id,
                    preference_type="ingredient",
                    preference_value=ingredient,
                    score_delta=weight
                )
            )

        for tag in recipe.search_tags or []:
            updated.append(
                self.add_score(
                    user_id=user_id,
                    preference_type="intent",
                    preference_value=tag,
                    score_delta=weight
                )
            )

        return updated