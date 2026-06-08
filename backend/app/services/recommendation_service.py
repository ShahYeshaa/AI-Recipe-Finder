# from app.models.recipe import Recipe
# from app.models.favorite import Favorite
# from app.models.interaction import Interaction
# from app.models.user_preference import UserPreference


# class RecommendationService:

#     def __init__(self, db):
#         self.db = db

#     def get_personalized_recommendations(
#         self,
#         user_id: str,
#         limit: int = 10
#     ):
#         preferences = self._get_user_preferences(user_id)
#         favorite_recipe_ids = self._get_favorite_recipe_ids(user_id)
#         viewed_recipe_ids = self._get_viewed_recipe_ids(user_id)

#         recipes = self.db.query(Recipe).all()

#         scored = []

#         for recipe in recipes:
#             if recipe.id in favorite_recipe_ids:
#                 continue

#             score = 0
#             reasons = []

#             for pref in preferences:
#                 pref_type = pref.preference_type
#                 pref_value = pref.preference_value.lower()
#                 pref_score = pref.score

#                 if (
#                     pref_type == "cuisine"
#                     and recipe.cuisine
#                     and recipe.cuisine.lower() == pref_value
#                 ):
#                     score += pref_score * 2
#                     reasons.append(f"Matches preferred cuisine: {recipe.cuisine}")

#                 elif (
#                     pref_type == "meal_type"
#                     and recipe.meal_type
#                     and recipe.meal_type.lower() == pref_value
#                 ):
#                     score += pref_score * 1.5
#                     reasons.append(f"Matches preferred meal type: {recipe.meal_type}")

#                 elif (
#                     pref_type == "difficulty"
#                     and recipe.difficulty
#                     and recipe.difficulty.lower() == pref_value
#                 ):
#                     score += pref_score
#                     reasons.append(f"Matches preferred difficulty: {recipe.difficulty}")

#                 elif pref_type == "ingredient":
#                     recipe_ingredients = {
#                         str(item).lower()
#                         for item in recipe.normalized_ingredients or []
#                     }

#                     if pref_value in recipe_ingredients:
#                         score += pref_score * 1.2
#                         reasons.append(f"Uses preferred ingredient: {pref_value}")

#                 elif pref_type == "intent":
#                     recipe_tags = {
#                         str(tag).lower()
#                         for tag in recipe.search_tags or []
#                     }

#                     if pref_value in recipe_tags:
#                         score += pref_score
#                         reasons.append(f"Matches preference tag: {pref_value}")

#             if recipe.id in viewed_recipe_ids:
#                 score -= 2

#             if score > 0:
#                 scored.append(
#                     {
#                         "recipe_id": str(recipe.id),
#                         "recipe_name": recipe.recipe_name,
#                         "slug": recipe.slug,
#                         "cuisine": recipe.cuisine,
#                         "meal_type": recipe.meal_type,
#                         "difficulty": recipe.difficulty,
#                         "total_time": recipe.total_time,
#                         "summary": recipe.summary,
#                         "search_tags": recipe.search_tags,
#                         "is_vegetarian": recipe.is_vegetarian,
#                         "is_vegan": recipe.is_vegan,
#                         "score": round(score, 4),
#                         "reasons": reasons[:5]
#                     }
#                 )

#         scored.sort(
#             key=lambda item: item["score"],
#             reverse=True
#         )

#         return scored[:limit]

#     def get_similar_recipes(
#         self,
#         recipe_slug: str,
#         limit: int = 10
#     ):
#         base_recipe = (
#             self.db.query(Recipe)
#             .filter(Recipe.slug == recipe_slug)
#             .first()
#         )

#         if not base_recipe:
#             return []

#         recipes = (
#             self.db.query(Recipe)
#             .filter(Recipe.id != base_recipe.id)
#             .all()
#         )

#         scored = []

#         base_ingredients = {
#             str(item).lower()
#             for item in base_recipe.normalized_ingredients or []
#         }

#         base_tags = {
#             str(tag).lower()
#             for tag in base_recipe.search_tags or []
#         }

#         for recipe in recipes:
#             score = 0
#             reasons = []

#             if recipe.cuisine and base_recipe.cuisine:
#                 if recipe.cuisine.lower() == base_recipe.cuisine.lower():
#                     score += 5
#                     reasons.append(f"Same cuisine: {recipe.cuisine}")

#             if recipe.meal_type and base_recipe.meal_type:
#                 if recipe.meal_type.lower() == base_recipe.meal_type.lower():
#                     score += 4
#                     reasons.append(f"Same meal type: {recipe.meal_type}")

#             if recipe.difficulty and base_recipe.difficulty:
#                 if recipe.difficulty.lower() == base_recipe.difficulty.lower():
#                     score += 2
#                     reasons.append(f"Same difficulty: {recipe.difficulty}")

#             recipe_ingredients = {
#                 str(item).lower()
#                 for item in recipe.normalized_ingredients or []
#             }

#             ingredient_overlap = base_ingredients.intersection(
#                 recipe_ingredients
#             )

#             if ingredient_overlap:
#                 score += len(ingredient_overlap) * 2
#                 reasons.append(
#                     f"Shared ingredients: {', '.join(sorted(ingredient_overlap)[:5])}"
#                 )

#             recipe_tags = {
#                 str(tag).lower()
#                 for tag in recipe.search_tags or []
#             }

#             tag_overlap = base_tags.intersection(recipe_tags)

#             if tag_overlap:
#                 score += len(tag_overlap)
#                 reasons.append(
#                     f"Shared tags: {', '.join(sorted(tag_overlap)[:5])}"
#                 )

#             if score > 0:
#                 scored.append(
#                     {
#                         "recipe_id": str(recipe.id),
#                         "recipe_name": recipe.recipe_name,
#                         "slug": recipe.slug,
#                         "cuisine": recipe.cuisine,
#                         "meal_type": recipe.meal_type,
#                         "difficulty": recipe.difficulty,
#                         "total_time": recipe.total_time,
#                         "summary": recipe.summary,
#                         "search_tags": recipe.search_tags,
#                         "is_vegetarian": recipe.is_vegetarian,
#                         "is_vegan": recipe.is_vegan,
#                         "score": round(score, 4),
#                         "reasons": reasons[:5]
#                     }
#                 )

#         scored.sort(
#             key=lambda item: item["score"],
#             reverse=True
#         )

#         return scored[:limit]

#     def _get_user_preferences(self, user_id: str):
#         return (
#             self.db.query(UserPreference)
#             .filter(UserPreference.user_id == user_id)
#             .order_by(UserPreference.score.desc())
#             .all()
#         )

#     def _get_favorite_recipe_ids(self, user_id: str):
#         favorites = (
#             self.db.query(Favorite)
#             .filter(Favorite.user_id == user_id)
#             .all()
#         )

#         return {
#             favorite.recipe_id
#             for favorite in favorites
#         }

#     def _get_viewed_recipe_ids(self, user_id: str):
#         interactions = (
#             self.db.query(Interaction)
#             .filter(Interaction.user_id == user_id)
#             .all()
#         )

#         return {
#             interaction.recipe_id
#             for interaction in interactions
#         }

from app.models.recipe import Recipe
from app.models.favorite import Favorite
from app.models.interaction import Interaction
from app.models.user_preference import UserPreference


class RecommendationService:

    COMMON_INGREDIENTS = {
        "water",
        "salt",
        "pepper",
        "black pepper",
        "ground black pepper",
        "sugar",
        "white sugar",
        "brown sugar",
        "oil",
        "vegetable oil",
        "olive oil",
        "butter",
        "flour",
        "all-purpose flour"
    }

    GENERIC_TAGS = {
        "quick",
        "snack",
        "lunch",
        "dinner",
        "breakfast",
        "easy",
        "medium",
        "hard",
        "low-fat",
        "low-sodium"
    }

    def __init__(self, db):
        self.db = db

    def get_personalized_recommendations(
        self,
        user_id: str,
        limit: int = 10
    ):
        preferences = self._get_user_preferences(user_id)
        favorite_recipe_ids = self._get_favorite_recipe_ids(user_id)
        viewed_recipe_ids = self._get_viewed_recipe_ids(user_id)

        recipes = self.db.query(Recipe).all()

        scored = []

        for recipe in recipes:
            if recipe.id in favorite_recipe_ids:
                continue

            score = 0
            reasons = []

            recipe_ingredients = self._clean_ingredients(
                recipe.normalized_ingredients
            )

            recipe_tags = {
                str(tag).strip().lower()
                for tag in recipe.search_tags or []
            }

            for pref in preferences:
                pref_type = pref.preference_type
                pref_value = pref.preference_value.lower().strip()
                pref_score = min(pref.score, 20)

                if (
                    pref_type == "cuisine"
                    and recipe.cuisine
                    and recipe.cuisine.lower() == pref_value
                ):
                    score += pref_score * 2.5
                    reasons.append(
                        f"Matches preferred cuisine: {recipe.cuisine}"
                    )

                elif (
                    pref_type == "meal_type"
                    and recipe.meal_type
                    and recipe.meal_type.lower() == pref_value
                ):
                    score += pref_score * 2.0
                    reasons.append(
                        f"Matches preferred meal type: {recipe.meal_type}"
                    )

                elif (
                    pref_type == "difficulty"
                    and recipe.difficulty
                    and recipe.difficulty.lower() == pref_value
                ):
                    score += pref_score * 0.8
                    reasons.append(
                        f"Matches preferred difficulty: {recipe.difficulty}"
                    )

                elif pref_type == "ingredient":
                    if pref_value in self.COMMON_INGREDIENTS:
                        continue

                    if pref_value in recipe_ingredients:
                        score += pref_score * 2.2
                        reasons.append(
                            f"Uses preferred ingredient: {pref_value}"
                        )

                elif pref_type == "intent":
                    if pref_value in self.GENERIC_TAGS:
                        tag_weight = 0.3
                    else:
                        tag_weight = 0.8

                    if pref_value in recipe_tags:
                        score += pref_score * tag_weight
                        reasons.append(
                            f"Matches preference tag: {pref_value}"
                        )

            if recipe.id in viewed_recipe_ids:
                score -= 3

            if score > 0:
                scored.append(
                    self._serialize_recommendation(
                        recipe=recipe,
                        score=score,
                        reasons=reasons
                    )
                )

        scored.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return scored[:limit]

    def get_similar_recipes(
        self,
        recipe_slug: str,
        limit: int = 10
    ):
        base_recipe = (
            self.db.query(Recipe)
            .filter(Recipe.slug == recipe_slug)
            .first()
        )

        if not base_recipe:
            return []

        recipes = (
            self.db.query(Recipe)
            .filter(Recipe.id != base_recipe.id)
            .all()
        )

        scored = []

        base_ingredients = self._clean_ingredients(
            base_recipe.normalized_ingredients
        )

        base_tags = {
            str(tag).strip().lower()
            for tag in base_recipe.search_tags or []
            if str(tag).strip().lower() not in self.GENERIC_TAGS
        }

        for recipe in recipes:
            score = 0
            reasons = []

            if recipe.cuisine and base_recipe.cuisine:
                if recipe.cuisine.lower() == base_recipe.cuisine.lower():
                    score += 6
                    reasons.append(f"Same cuisine: {recipe.cuisine}")

            if recipe.meal_type and base_recipe.meal_type:
                if recipe.meal_type.lower() == base_recipe.meal_type.lower():
                    score += 5
                    reasons.append(f"Same meal type: {recipe.meal_type}")

            if recipe.difficulty and base_recipe.difficulty:
                if recipe.difficulty.lower() == base_recipe.difficulty.lower():
                    score += 1
                    reasons.append(
                        f"Same difficulty: {recipe.difficulty}"
                    )

            recipe_ingredients = self._clean_ingredients(
                recipe.normalized_ingredients
            )

            ingredient_overlap = base_ingredients.intersection(
                recipe_ingredients
            )

            if ingredient_overlap:
                score += len(ingredient_overlap) * 3
                reasons.append(
                    "Shared important ingredients: "
                    + ", ".join(sorted(ingredient_overlap)[:5])
                )

            recipe_tags = {
                str(tag).strip().lower()
                for tag in recipe.search_tags or []
                if str(tag).strip().lower() not in self.GENERIC_TAGS
            }

            tag_overlap = base_tags.intersection(recipe_tags)

            if tag_overlap:
                score += len(tag_overlap) * 1.5
                reasons.append(
                    "Shared meaningful tags: "
                    + ", ".join(sorted(tag_overlap)[:5])
                )

            if (
                recipe.is_vegetarian == base_recipe.is_vegetarian
                and recipe.is_vegan == base_recipe.is_vegan
            ):
                score += 2
                reasons.append("Similar dietary profile")

            if score > 0:
                scored.append(
                    self._serialize_recommendation(
                        recipe=recipe,
                        score=score,
                        reasons=reasons
                    )
                )

        scored.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return scored[:limit]

    def _clean_ingredients(self, ingredients):
        return {
            str(item).strip().lower()
            for item in ingredients or []
            if str(item).strip().lower() not in self.COMMON_INGREDIENTS
        }

    def _serialize_recommendation(
        self,
        recipe,
        score,
        reasons
    ):
        return {
            "recipe_id": str(recipe.id),
            "recipe_name": recipe.recipe_name,
            "slug": recipe.slug,
            "cuisine": recipe.cuisine,
            "meal_type": recipe.meal_type,
            "difficulty": recipe.difficulty,
            "total_time": recipe.total_time,
            "summary": recipe.summary,
            "search_tags": recipe.search_tags,
            "is_vegetarian": recipe.is_vegetarian,
            "is_vegan": recipe.is_vegan,
            "score": round(score, 4),
            "reasons": reasons[:5]
        }

    def _get_user_preferences(self, user_id: str):
        return (
            self.db.query(UserPreference)
            .filter(UserPreference.user_id == user_id)
            .order_by(UserPreference.score.desc())
            .all()
        )

    def _get_favorite_recipe_ids(self, user_id: str):
        favorites = (
            self.db.query(Favorite)
            .filter(Favorite.user_id == user_id)
            .all()
        )

        return {
            favorite.recipe_id
            for favorite in favorites
        }

    def _get_viewed_recipe_ids(self, user_id: str):
        interactions = (
            self.db.query(Interaction)
            .filter(Interaction.user_id == user_id)
            .all()
        )

        return {
            interaction.recipe_id
            for interaction in interactions
        }
    
    # def get_trending_recipes(
    #     self,
    #     limit: int = 10
    # ):
    #     recipes = self.db.query(Recipe).all()

    #     scored = []

    #     for recipe in recipes:
    #         favorite_count = (
    #             self.db.query(Favorite)
    #             .filter(Favorite.recipe_id == recipe.id)
    #             .count()
    #         )

    #         interaction = (
    #             self.db.query(Interaction)
    #             .filter(Interaction.recipe_id == recipe.id)
    #             .first()
    #         )

    #         view_count = interaction.view_count if interaction else 0

    #         score = (
    #             favorite_count * 5
    #             + view_count * 1
    #         )

    #         if score <= 0:
    #             continue

    #         scored.append(
    #             self._serialize_recommendation(
    #                 recipe=recipe,
    #                 score=score,
    #                 reasons=[
    #                     f"{favorite_count} favorites",
    #                     f"{view_count} views"
    #                 ]
    #             )
    #         )

    #     scored.sort(
    #         key=lambda item: item["score"],
    #         reverse=True
    #     )

    #     return scored[:limit]

    def get_trending_recipes(
        self,
        limit: int = 10
    ):
        recipes = self.db.query(Recipe).all()

        scored = []

        for recipe in recipes:
            favorite_count = (
                self.db.query(Favorite)
                .filter(Favorite.recipe_id == recipe.id)
                .count()
            )

            interactions = (
                self.db.query(Interaction)
                .filter(Interaction.recipe_id == recipe.id)
                .all()
            )

            view_count = sum(
                interaction.view_count
                for interaction in interactions
            )

            score = (
                favorite_count * 5
                + view_count
            )

            if score <= 0:
                continue

            scored.append(
                self._serialize_recommendation(
                    recipe=recipe,
                    score=score,
                    reasons=[
                        f"{favorite_count} favorites",
                        f"{view_count} views"
                    ]
                )
            )

        scored.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return scored[:limit]