from app.models.recipe import Recipe
from app.services.vector_service import VectorService
from app.services.search_log_service import SearchLogService
from app.services.preference_service import PreferenceService
from app.services.query_understanding_service import QueryUnderstandingService
# from app.services.llm_reranker_service import LLMRerankerService

class SearchService:

    def __init__(self, db):

        self.db = db

        self.vector_service = (
            VectorService()
        )

        self.search_log_service = (
            SearchLogService(db)
        )

        self.preference_service = (
            PreferenceService(db)
        )

        # self.llm_reranker_service = LLMRerankerService()

    def _ingredient_matches(
        self,
        user_ingredient: str,
        recipe_ingredient: str
    ) -> bool:

        user_ingredient = user_ingredient.strip().lower()
        recipe_ingredient = recipe_ingredient.strip().lower()

        if user_ingredient == recipe_ingredient:
            return True

        if user_ingredient in recipe_ingredient:
            return True

        if recipe_ingredient in user_ingredient:
            return True

        return False
    
    # def _merge_hybrid_results(
    #     self,
    #     ingredient_results: list[dict],
    #     structured_results: list[dict],
    #     limit: int = 20
    # ):

    #     merged = {}

    #     for item in ingredient_results:
    #         slug = item["slug"]

    #         merged[slug] = {
    #             **item,
    #             "search_modes": ["ingredient"],
    #             "combined_score": item.get("match_score", 0)
    #         }

    #     for item in structured_results:
    #         slug = item["slug"]

    #         if slug in merged:
    #             merged[slug]["search_modes"].append("structured")
    #             merged[slug]["combined_score"] += item.get("score", 0)

    #             merged[slug]["matched_filters"] = item.get(
    #                 "matched_filters",
    #                 []
    #             )

    #             merged[slug]["search_tags"] = item.get(
    #                 "search_tags",
    #                 []
    #             )

    #         else:
    #             merged[slug] = {
    #                 **item,
    #                 "search_modes": ["structured"],
    #                 "combined_score": item.get("score", 0)
    #             }

    #     results = list(merged.values())

    #     results.sort(
    #         key=lambda item: item["combined_score"],
    #         reverse=True
    #     )

    #     return results[:limit]
    def _merge_hybrid_results(
        self,
        ingredient_results: list[dict],
        structured_results: list[dict],
        limit: int = 20
    ):

        merged = {}

        # Ingredients = highest priority
        for item in ingredient_results:
            slug = item["slug"]

            ingredient_score = item.get("match_score", 0)

            merged[slug] = {
                **item,
                "search_modes": ["ingredient"],
                "ingredient_priority": 1,
                "time_priority": 0,
                "cuisine_priority": 0,
                "meal_type_priority": 0,
                "other_priority": 0,
                "combined_score": 100 + ingredient_score
            }

        for item in structured_results:
            slug = item["slug"]

            matched_filters = item.get(
                "matched_filters",
                []
            )

            time_score = 0
            cuisine_score = 0
            meal_type_score = 0
            other_score = 0

            for matched_filter in matched_filters:

                if matched_filter.startswith("time:"):
                    time_score += 40

                elif matched_filter.startswith("cuisine:"):
                    cuisine_score += 30

                elif matched_filter.startswith("meal_type:"):
                    meal_type_score += 20

                else:
                    other_score += 5

            structured_score = (
                time_score
                + cuisine_score
                + meal_type_score
                + other_score
            )

            if slug in merged:
                merged[slug]["search_modes"].append("structured")
                merged[slug]["matched_filters"] = matched_filters
                merged[slug]["search_tags"] = item.get("search_tags", [])

                merged[slug]["time_priority"] += time_score
                merged[slug]["cuisine_priority"] += cuisine_score
                merged[slug]["meal_type_priority"] += meal_type_score
                merged[slug]["other_priority"] += other_score
                merged[slug]["combined_score"] += structured_score

            else:
                merged[slug] = {
                    **item,
                    "search_modes": ["structured"],
                    "ingredient_priority": 0,
                    "time_priority": time_score,
                    "cuisine_priority": cuisine_score,
                    "meal_type_priority": meal_type_score,
                    "other_priority": other_score,
                    "combined_score": structured_score
                }

        results = list(merged.values())

        results.sort(
            key=lambda item: (
                item["ingredient_priority"],
                item["time_priority"],
                item["cuisine_priority"],
                item["meal_type_priority"],
                item["other_priority"],
                item["combined_score"]
            ),
            reverse=True
        )

        return results[:limit]

    def search(
        self,
        query: str,
        current_user=None,
        top_k: int = 20
    ):

        user_id = (
            current_user.id
            if current_user
            else None
        )

        self.search_log_service.log_search(
            query=query,
            user_id=user_id
        )

        if current_user:
            self.preference_service.update_from_search_query(
                user_id=current_user.id,
                query=query
            )

        matches = self.vector_service.search(
            query=query,
            top_k=top_k
        )

        recipe_scores = []

        for match in matches:

            metadata = match.metadata or {}

            recipe_id = metadata.get(
                "recipe_id"
            )

            if not recipe_id:
                continue

            recipe = (
                self.db.query(Recipe)
                .filter(
                    Recipe.id == recipe_id
                )
                .first()
            )

            if not recipe:
                continue

            score = float(match.score)

            if current_user:

                score += self._preference_boost(
                    current_user.id,
                    recipe
                )

            recipe_scores.append(
                {
                    "recipe": recipe,
                    "score": score
                }
            )

        recipe_scores.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return [
            item["recipe"]
            for item in recipe_scores
        ]

    def _preference_boost(
        self,
        user_id,
        recipe
    ):

        preferences = (
            self.preference_service
            .repo
            .get_user_preferences(
                user_id
            )
        )

        boost = 0.0

        for pref in preferences:

            if (
                pref.preference_type == "cuisine"
                and recipe.cuisine
                and pref.preference_value.lower()
                == recipe.cuisine.lower()
            ):
                boost += (
                    pref.score * 0.02
                )

            elif (
                pref.preference_type == "meal_type"
                and recipe.meal_type
                and pref.preference_value.lower()
                == recipe.meal_type.lower()
            ):
                boost += (
                    pref.score * 0.01
                )

        return boost
    

    def search_by_ingredients(
        self,
        ingredients: list[str],
        current_user=None,
        limit: int = 20
    ):

        cleaned_ingredients = self._normalize_ingredient_input(
            ingredients
        )

        if not cleaned_ingredients:
            return []

        user_id = current_user.id if current_user else None

        self.search_log_service.log_search(
            query=", ".join(cleaned_ingredients),
            user_id=user_id
        )

        if current_user:
            self.preference_service.update_from_search_query(
                user_id=current_user.id,
                query=", ".join(cleaned_ingredients)
            )

        user_ingredient_set = set(cleaned_ingredients)

        recipes = (
            self.db.query(Recipe)
            .filter(Recipe.normalized_ingredients.isnot(None))
            .all()
        )

        results = []

        for recipe in recipes:

            recipe_ingredients = self._normalize_recipe_ingredients(
                recipe.normalized_ingredients
            )

            if not recipe_ingredients:
                continue

            # matching_ingredients = sorted(
            #     user_ingredient_set.intersection(
            #         recipe_ingredients
            #     )
            # ) 

            matching_ingredients = []

            for user_ingredient in user_ingredient_set:
                for recipe_ingredient in recipe_ingredients:
                    if self._ingredient_matches(
                        user_ingredient,
                        recipe_ingredient
                    ):
                        matching_ingredients.append(recipe_ingredient)

            matching_ingredients = sorted(set(matching_ingredients))

            if not matching_ingredients:
                continue

            # missing_ingredients = sorted(
            #     recipe_ingredients.difference(
            #         user_ingredient_set
            #     )
            # )
            missing_ingredients = sorted(
                ingredient
                for ingredient in recipe_ingredients
                if ingredient not in matching_ingredients
            )

            match_score = (
                len(matching_ingredients)
                / len(user_ingredient_set)
            )

            coverage_score = (
                len(matching_ingredients)
                / len(recipe_ingredients)
            )

            final_score = (
                match_score * 0.75
                + coverage_score * 0.25
            )

            results.append(
                {
                    "recipe_id": str(recipe.id),
                    "recipe_name": recipe.recipe_name,
                    "slug": recipe.slug,
                    "cuisine": recipe.cuisine,
                    "meal_type": recipe.meal_type,
                    "difficulty": recipe.difficulty,
                    "total_time": recipe.total_time,
                    "summary": recipe.summary,
                    "matching_ingredients": matching_ingredients,
                    "missing_ingredients": missing_ingredients,
                    "match_score": round(final_score, 4),
                    "match_percentage": round(match_score * 100, 2)
                }
            )

        results.sort(
            key=lambda item: (
                item["match_score"],
                len(item["matching_ingredients"]),
                -len(item["missing_ingredients"])
            ),
            reverse=True
        )

        return results[:limit]

    def _normalize_ingredient_input(
        self,
        ingredients: list[str]
    ) -> list[str]:

        cleaned = []

        for ingredient in ingredients:

            if not ingredient:
                continue

            parts = (
                str(ingredient)
                .lower()
                .replace(" and ", ",")
                .split(",")
            )

            for part in parts:
                value = part.strip()

                if value:
                    cleaned.append(value)

        return sorted(set(cleaned))

    def _normalize_recipe_ingredients(
        self,
        ingredients
    ) -> set[str]:

        if not ingredients:
            return set()

        return {
            str(item).strip().lower()
            for item in ingredients
            if str(item).strip()
        }


    # def search_by_filters(
    #     self,
    #     cuisines: list[str] | None = None,
    #     meal_types: list[str] | None = None,
    #     difficulties: list[str] | None = None,
    #     tags: list[str] | None = None,
    #     max_total_time: int | None = None,
    #     current_user=None,
    #     limit: int = 20
    # ):

    #     cuisines = self._normalize_filter_values(cuisines)
    #     meal_types = self._normalize_filter_values(meal_types)
    #     difficulties = self._normalize_filter_values(difficulties)
    #     tags = self._normalize_filter_values(tags)
    #     query_text = " ".join(
    #         cuisines + meal_types + difficulties + tags
    #     )

    #     if max_total_time:
    #         query_text += f" under {max_total_time} minutes"

    #     user_id = current_user.id if current_user else None

    #     self.search_log_service.log_search(
    #         query=query_text or "structured_search",
    #         user_id=user_id
    #     )

    #     if current_user and query_text:
    #         self.preference_service.update_from_search_query(
    #             user_id=current_user.id,
    #             query=query_text
    #         )

    #     recipes = (
    #         self.db.query(Recipe)
    #         .all()
    #     )

    #     results = []

    #     for recipe in recipes:

    #         score = 0
    #         matched_filters = []

    #         if cuisines:
    #             recipe_cuisine = (
    #                 recipe.cuisine or ""
    #             ).strip().lower()

    #             if recipe_cuisine in cuisines:
    #                 score += 3
    #                 matched_filters.append(
    #                     f"cuisine:{recipe.cuisine}"
    #                 )

    #         if meal_types:
    #             recipe_meal_type = (
    #                 recipe.meal_type or ""
    #             ).strip().lower()

    #             if recipe_meal_type in meal_types:
    #                 score += 3
    #                 matched_filters.append(
    #                     f"meal_type:{recipe.meal_type}"
    #                 )

    #         if difficulties:
    #             recipe_difficulty = (
    #                 recipe.difficulty or ""
    #             ).strip().lower()

    #             if recipe_difficulty in difficulties:
    #                 score += 2
    #                 matched_filters.append(
    #                     f"difficulty:{recipe.difficulty}"
    #                 )

    #         if tags:
    #             recipe_tags = {
    #                 str(tag).strip().lower()
    #                 for tag in recipe.search_tags or []
    #             }

    #             matched_tags = sorted(
    #                 set(tags).intersection(recipe_tags)
    #             )

    #             if matched_tags:
    #                 score += len(matched_tags) * 2

    #                 for tag in matched_tags:
    #                     matched_filters.append(
    #                         f"tag:{tag}"
    #                     )

    #         if max_total_time is not None:
    #             if recipe.total_time and recipe.total_time <= max_total_time:
    #                 score += 2
    #                 matched_filters.append(
    #                     f"time:<={max_total_time}"
    #                 )

    #         if score <= 0:
    #             continue

    #         if current_user:
    #             score += self._preference_boost(
    #                 current_user.id,
    #                 recipe
    #             )

    #         results.append(
    #             {
    #                 "recipe_id": str(recipe.id),
    #                 "recipe_name": recipe.recipe_name,
    #                 "slug": recipe.slug,
    #                 "cuisine": recipe.cuisine,
    #                 "meal_type": recipe.meal_type,
    #                 "difficulty": recipe.difficulty,
    #                 "total_time": recipe.total_time,
    #                 "summary": recipe.summary,
    #                 "search_tags": recipe.search_tags,
    #                 "matched_filters": matched_filters,
    #                 "score": round(score, 4)
    #             }
    #         )

    #     results.sort(
    #         key=lambda item: (
    #             item["score"],
    #             -item["total_time"] if item["total_time"] else 0
    #         ),
    #         reverse=True
    #     )

    #     return results[:limit]

    def search_by_filters(
        self,
        cuisines: list[str] | None = None,
        meal_types: list[str] | None = None,
        difficulties: list[str] | None = None,
        tags: list[str] | None = None,
        max_total_time: int | None = None,
        dietary_filters: dict | None = None,
        current_user=None,
        limit: int = 20
    ):

        cuisines = self._normalize_filter_values(cuisines)
        meal_types = self._normalize_filter_values(meal_types)
        difficulties = self._normalize_filter_values(difficulties)
        tags = self._normalize_filter_values(tags)
        dietary_filters = dietary_filters or {}

        query_text = " ".join(
            cuisines + meal_types + difficulties + tags
        )

        if max_total_time:
            query_text += f" under {max_total_time} minutes"

        user_id = current_user.id if current_user else None

        self.search_log_service.log_search(
            query=query_text or "structured_search",
            user_id=user_id
        )

        if current_user and query_text:
            self.preference_service.update_from_search_query(
                user_id=current_user.id,
                query=query_text
            )

        recipes = self.db.query(Recipe).all()

        results = []

        for recipe in recipes:

            if dietary_filters.get("is_vegetarian") is True:
                if not recipe.is_vegetarian:
                    continue

            if dietary_filters.get("is_vegan") is True:
                if not recipe.is_vegan:
                    continue

            score = 0
            matched_filters = []

            if dietary_filters.get("is_vegetarian") is True:
                score += 50
                matched_filters.append("dietary:is_vegetarian")

            if dietary_filters.get("is_vegan") is True:
                score += 60
                matched_filters.append("dietary:is_vegan")

            if cuisines:
                recipe_cuisine = (recipe.cuisine or "").strip().lower()

                if recipe_cuisine in cuisines:
                    score += 3
                    matched_filters.append(f"cuisine:{recipe.cuisine}")

            if meal_types:
                recipe_meal_type = (recipe.meal_type or "").strip().lower()

                if recipe_meal_type in meal_types:
                    score += 3
                    matched_filters.append(f"meal_type:{recipe.meal_type}")

            if difficulties:
                recipe_difficulty = (recipe.difficulty or "").strip().lower()

                if recipe_difficulty in difficulties:
                    score += 2
                    matched_filters.append(f"difficulty:{recipe.difficulty}")

            if tags:
                recipe_tags = {
                    str(tag).strip().lower()
                    for tag in recipe.search_tags or []
                }

                matched_tags = sorted(
                    set(tags).intersection(recipe_tags)
                )

                if matched_tags:
                    score += len(matched_tags) * 2

                    for tag in matched_tags:
                        matched_filters.append(f"tag:{tag}")

            if max_total_time is not None:
                if recipe.total_time and recipe.total_time <= max_total_time:
                    score += 2
                    matched_filters.append(f"time:<={max_total_time}")

            if score <= 0:
                continue

            if current_user:
                score += self._preference_boost(
                    current_user.id,
                    recipe
                )

            results.append(
                {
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
                    "contains_meat": recipe.contains_meat,
                    "contains_seafood": recipe.contains_seafood,
                    "contains_dairy": recipe.contains_dairy,
                    "contains_egg": recipe.contains_egg,
                    "matched_filters": matched_filters,
                    "score": round(score, 4)
                }
            )

        results.sort(
            key=lambda item: (
                item["score"],
                -item["total_time"] if item["total_time"] else 0
            ),
            reverse=True
        )

        return results[:limit]

    def _normalize_filter_values(
        self,
        values
    ) -> list[str]:

        if not values:
            return []

        cleaned = []

        for value in values:

            if not value:
                continue

            cleaned.append(
                str(value).strip().lower()
            )

        return sorted(set(cleaned))
    
    # def search_from_query(
    #     self,
    #     query: str,
    #     current_user=None,
    #     limit: int = 20
    # ):

    #     understanding = (
    #         QueryUnderstandingService(self.db)
    #         .understand_recipe_search_query(query)
    #     )

    #     intent = understanding["intent"]

    #     if intent == "ingredient_search":
    #         results = self.search_by_ingredients(
    #             ingredients=understanding["ingredients"],
    #             current_user=current_user,
    #             limit=limit
    #         )

    #     elif intent == "structured_recipe_search":
    #         results = self.search_by_filters(
    #             cuisines=understanding["cuisines"],
    #             meal_types=understanding["meal_types"],
    #             difficulties=understanding["difficulties"],
    #             tags=understanding["tags"],
    #             max_total_time=understanding["max_total_time"],
    #             current_user=current_user,
    #             limit=limit
    #         )

    #     elif intent == "hybrid_recipe_search":
    #         ingredient_results = self.search_by_ingredients(
    #             ingredients=understanding["ingredients"],
    #             current_user=current_user,
    #             limit=limit
    #         )

    #         structured_results = self.search_by_filters(
    #             cuisines=understanding["cuisines"],
    #             meal_types=understanding["meal_types"],
    #             difficulties=understanding["difficulties"],
    #             tags=understanding["tags"],
    #             max_total_time=understanding["max_total_time"],
    #             current_user=current_user,
    #             limit=limit
    #         )

    #         results = self._merge_hybrid_results(
    #             ingredient_results=ingredient_results,
    #             structured_results=structured_results,
    #             limit=limit
    #         )

    #     else:
    #         results = self.search(
    #             query=query,
    #             current_user=current_user,
    #             top_k=limit
    #         )

    #     return {
    #         "query": query,
    #         "understanding": understanding,
    #         "results": results
    #     }

    def search_from_query(
        self,
        query: str,
        current_user=None,
        limit: int = 20
    ):

        understanding = (
            QueryUnderstandingService(self.db)
            .understand_recipe_search_query(query)
        )

        intent = understanding["intent"]

        if intent == "ingredient_search":
            results = self.search_by_ingredients(
                ingredients=understanding["ingredients"],
                current_user=current_user,
                limit=limit
            )

        elif intent == "structured_recipe_search":
            results = self.search_by_filters(
                cuisines=understanding["cuisines"],
                meal_types=understanding["meal_types"],
                difficulties=understanding["difficulties"],
                tags=understanding["tags"],
                max_total_time=understanding["max_total_time"],
                dietary_filters=understanding["dietary_filters"],
                current_user=current_user,
                limit=limit
            )

        elif intent == "hybrid_recipe_search":
            ingredient_results = self.search_by_ingredients(
                ingredients=understanding["ingredients"],
                current_user=current_user,
                limit=limit
            )

            structured_results = self.search_by_filters(
                cuisines=understanding["cuisines"],
                meal_types=understanding["meal_types"],
                difficulties=understanding["difficulties"],
                tags=understanding["tags"],
                max_total_time=understanding["max_total_time"],
                dietary_filters=understanding["dietary_filters"],
                current_user=current_user,
                limit=limit
            )

            results = self._merge_hybrid_results(
                ingredient_results=ingredient_results,
                structured_results=structured_results,
                limit=limit
            )

        else:
            results = self.search(
                query=query,
                current_user=current_user,
                top_k=limit
            )

        return {
            "query": query,
            "understanding": understanding,
            "results": results
        }
        # llm_recommendations = self.llm_reranker_service.rerank_recipes(
        #     query=query,
        #     understanding=understanding,
        #     candidates=results[:30],
        #     limit=limit
        # )

        # return {
        #     "query": query,
        #     "understanding": understanding,
        #     "results": results,
        #     # "llm_recommendations": llm_recommendations
        # }

    # def search_with_filters(
    #     self,
    #     q: str | None = None,
    #     cuisine: str | None = None,
    #     meal_type: str | None = None,
    #     difficulty: str | None = None,
    #     tags: list[str] | None = None,
    #     max_total_time: int | None = None,
    #     is_vegetarian: bool | None = None,
    #     is_vegan: bool | None = None,
    #     page: int = 1,
    #     limit: int = 20
    # ):
    #     query = self.db.query(Recipe)

    #     if q:
    #         query = query.filter(
    #             Recipe.recipe_name.ilike(f"%{q.strip()}%")
    #         )

    #     if cuisine:
    #         query = query.filter(
    #             Recipe.cuisine.ilike(cuisine.strip())
    #         )

    #     if meal_type:
    #         query = query.filter(
    #             Recipe.meal_type.ilike(meal_type.strip())
    #         )

    #     if difficulty:
    #         query = query.filter(
    #             Recipe.difficulty.ilike(difficulty.strip())
    #         )

    #     if max_total_time is not None:
    #         query = query.filter(
    #             Recipe.total_time <= max_total_time
    #         )

    #     if is_vegetarian is not None:
    #         query = query.filter(
    #             Recipe.is_vegetarian == is_vegetarian
    #         )

    #     if is_vegan is not None:
    #         query = query.filter(
    #             Recipe.is_vegan == is_vegan
    #         )

    #     # if tags:
    #     #     for tag in tags:
    #     #         query = query.filter(
    #     #             Recipe.search_tags.contains([tag])
    #     #         )

    #     total = query.count()

    #     offset = (page - 1) * limit

    #     recipes = (
    #         query
    #         .offset(offset)
    #         .limit(limit)
    #         .all()
    #     )
    #     all_recipes = query.all()

    #     if tags:
    #         normalized_tags = {
    #             tag.strip().lower()
    #             for tag in tags
    #             if tag.strip()
    #         }

    #         filtered_recipes = []

    #         for recipe in all_recipes:
    #             recipe_tags = {
    #                 str(tag).strip().lower()
    #                 for tag in recipe.search_tags or []
    #             }

    #             if normalized_tags.issubset(recipe_tags):
    #                 filtered_recipes.append(recipe)

    #         all_recipes = filtered_recipes

    #     total = len(all_recipes)

    #     offset = (page - 1) * limit

    #     recipes = all_recipes[offset: offset + limit]

    #     return {
    #         "page": page,
    #         "limit": limit,
    #         "total": total,
    #         "results": recipes
    #     }

    def search_with_filters(
        self,
        q: str | None = None,
        cuisine: str | None = None,
        meal_type: str | None = None,
        difficulty: str | None = None,
        tags: list[str] | None = None,
        max_total_time: int | None = None,
        is_vegetarian: bool | None = None,
        is_vegan: bool | None = None,
        page: int = 1,
        limit: int = 20
    ):
        query = self.db.query(Recipe)

        if q:
            query = query.filter(
                Recipe.recipe_name.ilike(f"%{q.strip()}%")
            )

        if cuisine:
            query = query.filter(
                Recipe.cuisine.ilike(cuisine.strip())
            )

        if meal_type:
            query = query.filter(
                Recipe.meal_type.ilike(meal_type.strip())
            )

        if difficulty:
            query = query.filter(
                Recipe.difficulty.ilike(difficulty.strip())
            )

        if max_total_time is not None:
            query = query.filter(
                Recipe.total_time <= max_total_time
            )

        if is_vegetarian is not None:
            query = query.filter(
                Recipe.is_vegetarian == is_vegetarian
            )

        if is_vegan is not None:
            query = query.filter(
                Recipe.is_vegan == is_vegan
            )

        all_recipes = query.all()

        if tags:
            normalized_tags = {
                tag.strip().lower()
                for tag in tags
                if tag.strip()
            }

            filtered_recipes = []

            for recipe in all_recipes:
                recipe_tags = {
                    str(tag).strip().lower()
                    for tag in recipe.search_tags or []
                }

                if normalized_tags.issubset(recipe_tags):
                    filtered_recipes.append(recipe)

            all_recipes = filtered_recipes

        total = len(all_recipes)

        offset = (page - 1) * limit

        recipes = all_recipes[offset: offset + limit]

        return {
            "page": page,
            "limit": limit,
            "total": total,
            "results": recipes
        }