# import re

# from app.models.recipe import Recipe


# class QueryUnderstandingService:

#     FILLER_WORDS = {
#         "what", "can", "i", "make", "cook", "with", "using",
#         "suggest", "me", "some", "recipe", "recipes", "dish",
#         "dishes", "food", "want", "something", "show", "find",
#         "please", "for", "under", "less", "than", "in", "within",
#         "available", "have", "having", "based", "on", "and", "or",
#         "a", "an", "the", "to"
#     }

#     def __init__(self, db):
#         self.db = db
#         self.vocabulary = self._load_vocabulary()

#     def understand_recipe_search_query(self, query: str) -> dict:
#         normalized_query = self._normalize_text(query)

#         cuisines = self._match_values(
#             normalized_query,
#             self.vocabulary["cuisines"]
#         )

#         meal_types = self._match_values(
#             normalized_query,
#             self.vocabulary["meal_types"]
#         )

#         difficulties = self._match_values(
#             normalized_query,
#             self.vocabulary["difficulties"]
#         )

#         tags = self._match_values(
#             normalized_query,
#             self.vocabulary["tags"]
#         )

#         ingredients = self._extract_ingredients(
#             normalized_query
#         )

#         max_total_time = self._extract_time_limit(
#             normalized_query
#         )

#         intent = self._detect_intent(
#             ingredients=ingredients,
#             cuisines=cuisines,
#             meal_types=meal_types,
#             difficulties=difficulties,
#             tags=tags,
#             max_total_time=max_total_time
#         )

#         return {
#             "intent": intent,
#             "query": query,
#             "ingredients": ingredients,
#             "cuisines": cuisines,
#             "meal_types": meal_types,
#             "difficulties": difficulties,
#             "tags": tags,
#             "max_total_time": max_total_time
#         }

#     def _load_vocabulary(self) -> dict:
#         recipes = self.db.query(Recipe).all()

#         cuisines = set()
#         meal_types = set()
#         difficulties = set()
#         tags = set()
#         ingredients = set()

#         for recipe in recipes:
#             if recipe.cuisine:
#                 cuisines.add(recipe.cuisine)

#             if recipe.meal_type:
#                 meal_types.add(recipe.meal_type)

#             if recipe.difficulty:
#                 difficulties.add(recipe.difficulty)

#             for tag in recipe.search_tags or []:
#                 tags.add(str(tag))

#             for ingredient in recipe.normalized_ingredients or []:
#                 ingredients.add(str(ingredient))

#         return {
#             "cuisines": sorted(cuisines),
#             "meal_types": sorted(meal_types),
#             "difficulties": sorted(difficulties),
#             "tags": sorted(tags),
#             "ingredients": sorted(ingredients)
#         }

#     def _detect_intent(
#         self,
#         ingredients,
#         cuisines,
#         meal_types,
#         difficulties,
#         tags,
#         max_total_time
#     ) -> str:
#         has_ingredients = bool(ingredients)
#         has_filters = any([
#             cuisines,
#             meal_types,
#             difficulties,
#             tags,
#             max_total_time
#         ])

#         if has_ingredients and has_filters:
#             return "hybrid_recipe_search"

#         if has_ingredients:
#             return "ingredient_search"

#         if has_filters:
#             return "structured_recipe_search"

#         return "semantic_recipe_search"

#     def _extract_ingredients(self, text: str) -> list[str]:
#         ingredients = []

#         candidate_text = text

#         markers = [
#             " with ",
#             " using ",
#             " have ",
#             " having "
#         ]

#         marker_found = False

#         for marker in markers:
#             if marker in candidate_text:
#                 candidate_text = candidate_text.split(marker, 1)[1]
#                 marker_found = True
#                 break

#         if marker_found:
#             candidate_text = re.sub(
#                 r"\b(for|under|less than|within|in)\b.*$",
#                 "",
#                 candidate_text
#             )

#         tokens = self._tokenize(candidate_text)

#         for known_ingredient in self.vocabulary["ingredients"]:
#             known_normalized = self._normalize_text(known_ingredient)

#             if self._contains_phrase(candidate_text, known_normalized):
#                 ingredients.append(known_ingredient)
#                 continue

#             for token in tokens:
#                 if self._ingredient_token_matches(
#                     token,
#                     known_normalized
#                 ):
#                     ingredients.append(known_ingredient)
#                     break

#         return sorted(set(ingredients))

#     def _match_values(
#         self,
#         text: str,
#         values: list[str]
#     ) -> list[str]:
#         matched = []

#         for value in values:
#             normalized_value = self._normalize_text(value)

#             if self._contains_phrase(text, normalized_value):
#                 matched.append(value)

#         return sorted(set(matched))

#     def _extract_time_limit(self, text: str):
#         patterns = [
#             r"under\s+(\d+)\s*(minutes|minute|min|mins)?",
#             r"less than\s+(\d+)\s*(minutes|minute|min|mins)?",
#             r"within\s+(\d+)\s*(minutes|minute|min|mins)?",
#             r"in\s+(\d+)\s*(minutes|minute|min|mins)"
#         ]

#         for pattern in patterns:
#             match = re.search(pattern, text)

#             if match:
#                 return int(match.group(1))

#         return None

#     def _ingredient_token_matches(
#         self,
#         token: str,
#         known_ingredient: str
#     ) -> bool:
#         if not token:
#             return False

#         if token in self.FILLER_WORDS:
#             return False

#         if token == known_ingredient:
#             return True

#         if token in known_ingredient:
#             return True

#         return False

#     def _contains_phrase(
#         self,
#         text: str,
#         phrase: str
#     ) -> bool:
#         pattern = r"\b" + re.escape(phrase) + r"\b"

#         return re.search(pattern, text) is not None

#     def _tokenize(self, text: str) -> list[str]:
#         tokens = re.findall(
#             r"[a-zA-Z]+",
#             text.lower()
#         )

#         return [
#             token
#             for token in tokens
#             if token not in self.FILLER_WORDS
#         ]

#     def _normalize_text(self, text: str) -> str:
#         text = str(text or "").lower().strip()

#         text = text.replace("-", " ")

#         text = re.sub(
#             r"[^a-z0-9\s]",
#             " ",
#             text
#         )

#         text = re.sub(
#             r"\s+",
#             " ",
#             text
#         )

#         return text.strip()


import re

from app.models.recipe import Recipe


class QueryUnderstandingService:

    FILLER_WORDS = {
        "what", "can", "i", "make", "cook", "with", "using",
        "suggest", "me", "some", "recipe", "recipes", "dish",
        "dishes", "food", "want", "something", "show", "find",
        "please", "for", "under", "less", "than", "in", "within",
        "available", "have", "having", "based", "on", "and", "or",
        "a", "an", "the", "to", "from"
    }

    def __init__(self, db):
        self.db = db
        self.vocabulary = self._load_vocabulary()

    def _extract_dietary_filters(
        self,
        query: str
    ) -> dict:

        query = query.lower()

        dietary_filters = {
            "is_vegetarian": None,
            "is_vegan": None
        }

        vegetarian_terms = {
            "vegetarian",
            "veg"
        }

        vegan_terms = {
            "vegan"
        }

        if any(
            term in query
            for term in vegetarian_terms
        ):
            dietary_filters["is_vegetarian"] = True

        if any(
            term in query
            for term in vegan_terms
        ):
            dietary_filters["is_vegan"] = True
            dietary_filters["is_vegetarian"] = True

        return dietary_filters

    def _extract_known_ingredient_tokens(
        self,
        text: str
    ) -> list[str]:

        tokens = self._tokenize(text)

        non_ingredient_terms = set(
            self.vocabulary.get(
                "non_ingredient_terms",
                []
            )
        )

        ingredients = []

        for token in tokens:

            if token in non_ingredient_terms:
                continue

            for known_ingredient in self.vocabulary["ingredients"]:
                known_normalized = self._normalize_text(
                    known_ingredient
                )

                if token == known_normalized:
                    ingredients.append(token)
                    break

                known_tokens = known_normalized.split()

                if token in known_tokens:
                    ingredients.append(token)
                    break

        return sorted(set(ingredients))


    # def understand_recipe_search_query(self, query: str) -> dict:
    #     normalized_query = self._normalize_text(query)

    #     cuisines = self._match_values(
    #         normalized_query,
    #         self.vocabulary["cuisines"]
    #     )

    #     meal_types = self._match_values(
    #         normalized_query,
    #         self.vocabulary["meal_types"]
    #     )

    #     difficulties = self._match_values(
    #         normalized_query,
    #         self.vocabulary["difficulties"]
    #     )

    #     tags = self._match_values(
    #         normalized_query,
    #         self.vocabulary["tags"]
    #     )

    #     dietary_filters = self._extract_dietary_filters(tags)

    #     ingredients = self._extract_ingredients(
    #         normalized_query
    #     )

    #     max_total_time = self._extract_time_limit(
    #         normalized_query
    #     )

    #     intent = self._detect_intent(
    #         ingredients=ingredients,
    #         cuisines=cuisines,
    #         meal_types=meal_types,
    #         difficulties=difficulties,
    #         tags=tags,
    #         max_total_time=max_total_time
    #     )

    #     return {
    #         "intent": intent,
    #         "query": query,
    #         "ingredients": ingredients,
    #         "cuisines": cuisines,
    #         "meal_types": meal_types,
    #         "difficulties": difficulties,
    #         "tags": tags,
    #         "max_total_time": max_total_time,
    #         "dietary_filters":dietary_filters
    #     }

    def understand_recipe_search_query(self, query: str) -> dict:
        normalized_query = self._normalize_text(query)

        cuisines = self._match_values(
            normalized_query,
            self.vocabulary["cuisines"]
        )

        meal_types = self._match_values(
            normalized_query,
            self.vocabulary["meal_types"]
        )

        difficulties = self._match_values(
            normalized_query,
            self.vocabulary["difficulties"]
        )

        tags = self._match_values(
            normalized_query,
            self.vocabulary["tags"]
        )

        dietary_filters = self._extract_dietary_filters(normalized_query)

        ingredients = self._extract_ingredients(normalized_query)

        max_total_time = self._extract_time_limit(normalized_query)

        intent = self._detect_intent(
            ingredients=ingredients,
            cuisines=cuisines,
            meal_types=meal_types,
            difficulties=difficulties,
            tags=tags,
            max_total_time=max_total_time,
            dietary_filters=dietary_filters
        )

        return {
            "intent": intent,
            "query": query,
            "ingredients": ingredients,
            "cuisines": cuisines,
            "meal_types": meal_types,
            "difficulties": difficulties,
            "tags": tags,
            "max_total_time": max_total_time,
            "dietary_filters": dietary_filters
        }

    def _load_vocabulary(self) -> dict:
        recipes = self.db.query(Recipe).all()

        cuisines = set()
        meal_types = set()
        difficulties = set()
        tags = set()
        ingredients = set()

        for recipe in recipes:
            if recipe.cuisine:
                cuisines.add(str(recipe.cuisine))

            if recipe.meal_type:
                meal_types.add(str(recipe.meal_type))

            if recipe.difficulty:
                difficulties.add(str(recipe.difficulty))

            for tag in recipe.search_tags or []:
                tags.add(str(tag))

            for ingredient in recipe.normalized_ingredients or []:
                ingredients.add(str(ingredient))

        non_ingredient_terms = set()

        for value_group in [
            cuisines,
            meal_types,
            difficulties,
            tags
        ]:
            for value in value_group:
                normalized = self._normalize_text(value)

                if normalized:
                    non_ingredient_terms.add(normalized)

                for token in normalized.split():
                    if token:
                        non_ingredient_terms.add(token)

        return {
            "cuisines": sorted(cuisines),
            "meal_types": sorted(meal_types),
            "difficulties": sorted(difficulties),
            "tags": sorted(tags),
            "ingredients": sorted(ingredients),
            "non_ingredient_terms": sorted(non_ingredient_terms)
        }

    # def _detect_intent(
    #     self,
    #     ingredients,
    #     cuisines,
    #     meal_types,
    #     difficulties,
    #     tags,
    #     max_total_time
    # ) -> str:
    #     has_ingredients = bool(ingredients)
    #     has_filters = any([
    #         cuisines,
    #         meal_types,
    #         difficulties,
    #         tags,
    #         max_total_time
    #     ])

    #     if has_ingredients and has_filters:
    #         return "hybrid_recipe_search"

    #     if has_ingredients:
    #         return "ingredient_search"

    #     if has_filters:
    #         return "structured_recipe_search"

    #     return "semantic_recipe_search"

    def _detect_intent(
        self,
        ingredients,
        cuisines,
        meal_types,
        difficulties,
        tags,
        max_total_time,
        dietary_filters=None
    ) -> str:

        dietary_filters = dietary_filters or {}

        has_ingredients = bool(ingredients)

        has_dietary_filters = any(
            value is not None
            for value in dietary_filters.values()
        )

        has_filters = any([
            cuisines,
            meal_types,
            difficulties,
            tags,
            max_total_time,
            has_dietary_filters
        ])

        if has_ingredients and has_filters:
            return "hybrid_recipe_search"

        if has_ingredients:
            return "ingredient_search"

        if has_filters:
            return "structured_recipe_search"

        return "semantic_recipe_search"

    # def _extract_ingredients(self, text: str) -> list[str]:
    #     ingredients = []

    #     candidate_text = text

    #     markers = [
    #         " with ",
    #         " using ",
    #         " have ",
    #         " having ",
    #         " from "
    #     ]

    #     marker_found = False

    #     for marker in markers:
    #         if marker in candidate_text:
    #             candidate_text = candidate_text.split(marker, 1)[1]
    #             marker_found = True
    #             break

    #     if marker_found:
    #         candidate_text = re.sub(
    #             r"\b(for|under|less than|within|in)\b.*$",
    #             "",
    #             candidate_text
    #         )

    #     tokens = self._tokenize(candidate_text)

    #     non_ingredient_terms = set(
    #         self.vocabulary.get(
    #             "non_ingredient_terms",
    #             []
    #         )
    #     )

    #     for known_ingredient in self.vocabulary["ingredients"]:
    #         known_normalized = self._normalize_text(known_ingredient)

    #         if not known_normalized:
    #             continue

    #         if known_normalized in non_ingredient_terms:
    #             continue

    #         if self._contains_phrase(
    #             candidate_text,
    #             known_normalized
    #         ):
    #             ingredients.append(known_ingredient)
    #             continue

    #         for token in tokens:

    #             if token in non_ingredient_terms:
    #                 continue

    #             if self._ingredient_token_matches(
    #                 token,
    #                 known_normalized
    #             ):
    #                 ingredients.append(known_ingredient)
    #                 break

    #     return sorted(set(ingredients))

    def _extract_ingredients(self, text: str) -> list[str]:
        candidate_text = text

        markers = [
            " with ",
            " using ",
            " have ",
            " having ",
            " from "
        ]

        marker_found = False

        for marker in markers:
            if marker in candidate_text:
                candidate_text = candidate_text.split(marker, 1)[1]
                marker_found = True
                break

        ingredients = []

        non_ingredient_terms = set(
            self.vocabulary.get(
                "non_ingredient_terms",
                []
            )
        )

        if marker_found:
            candidate_text = re.sub(
                r"\b(for|under|less than|within|in)\b.*$",
                "",
                candidate_text
            )

            parts = re.split(
                r",| and |\+",
                candidate_text
            )

            for part in parts:
                value = self._normalize_text(part)

                if not value:
                    continue

                if value in self.FILLER_WORDS:
                    continue

                if value in non_ingredient_terms:
                    continue

                ingredients.append(value)

        if not ingredients:
            ingredients.extend(
                self._extract_known_ingredient_tokens(text)
            )

        return sorted(set(ingredients))

    def _match_values(
        self,
        text: str,
        values: list[str]
    ) -> list[str]:
        matched = []

        for value in values:
            normalized_value = self._normalize_text(value)

            if not normalized_value:
                continue

            if self._contains_phrase(
                text,
                normalized_value
            ):
                matched.append(value)

        return sorted(set(matched))

    def _extract_time_limit(self, text: str):
        patterns = [
            r"under\s+(\d+)\s*(minutes|minute|min|mins)?",
            r"less than\s+(\d+)\s*(minutes|minute|min|mins)?",
            r"within\s+(\d+)\s*(minutes|minute|min|mins)?",
            r"in\s+(\d+)\s*(minutes|minute|min|mins)"
        ]

        for pattern in patterns:
            match = re.search(
                pattern,
                text
            )

            if match:
                return int(
                    match.group(1)
                )

        return None

    def _ingredient_token_matches(
        self,
        token: str,
        known_ingredient: str
    ) -> bool:
        if not token:
            return False

        if token in self.FILLER_WORDS:
            return False

        if token == known_ingredient:
            return True

        if token in known_ingredient:
            return True

        return False

    def _contains_phrase(
        self,
        text: str,
        phrase: str
    ) -> bool:
        pattern = (
            r"\b"
            + re.escape(phrase)
            + r"\b"
        )

        return (
            re.search(
                pattern,
                text
            )
            is not None
        )

    def _tokenize(
        self,
        text: str
    ) -> list[str]:
        tokens = re.findall(
            r"[a-zA-Z]+",
            text.lower()
        )

        return [
            token
            for token in tokens
            if token not in self.FILLER_WORDS
        ]

    def _normalize_text(
        self,
        text: str
    ) -> str:
        text = str(text or "").lower().strip()

        text = text.replace(
            "-",
            " "
        )

        text = re.sub(
            r"[^a-z0-9\s]",
            " ",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()