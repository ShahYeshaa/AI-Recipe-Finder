import json
import re

from app.providers.llm.qwen_provider import QwenProvider


class LLMRerankerService:

    def __init__(self):
        self.llm = QwenProvider()

    def rerank_recipes(
        self,
        query: str,
        understanding: dict,
        candidates: list,
        limit: int = 10
    ) -> dict:

        compact_candidates = self._build_compact_candidates(
            candidates
        )

        if not compact_candidates:
            return {
                "recommendations": []
            }

        prompt = self._build_prompt(
            query=query,
            understanding=understanding,
            candidates=compact_candidates,
            limit=limit
        )

        try:
            response = self.llm.generate(
                prompt=prompt,
                temperature=0.1
            )

            return self._parse_json_response(
                response
            )

        except Exception as e:
            print(f"[LLM RERANK ERROR]: {e}")

            return {
                "recommendations": self._fallback_recommendations(
                    compact_candidates,
                    limit
                )
            }

    def _build_compact_candidates(
        self,
        candidates: list
    ) -> list[dict]:

        compact = []

        for item in candidates:

            if isinstance(item, dict):
                recipe_name = item.get("recipe_name")
                slug = item.get("slug")
                cuisine = item.get("cuisine")
                meal_type = item.get("meal_type")
                difficulty = item.get("difficulty")
                total_time = item.get("total_time")
                summary = item.get("summary")
                search_tags = item.get("search_tags")
                normalized_ingredients = (
                    item.get("normalized_ingredients")
                    or item.get("matching_ingredients")
                    or []
                )
                matching_ingredients = item.get("matching_ingredients", [])
                missing_ingredients = item.get("missing_ingredients", [])
                score = (
                    item.get("combined_score")
                    or item.get("score")
                    or item.get("match_score")
                )

            else:
                recipe_name = item.recipe_name
                slug = item.slug
                cuisine = item.cuisine
                meal_type = item.meal_type
                difficulty = item.difficulty
                total_time = item.total_time
                summary = item.summary
                search_tags = item.search_tags
                normalized_ingredients = item.normalized_ingredients
                matching_ingredients = []
                missing_ingredients = []
                score = None

            compact.append(
                {
                    "recipe_name": recipe_name,
                    "slug": slug,
                    "cuisine": cuisine,
                    "meal_type": meal_type,
                    "difficulty": difficulty,
                    "total_time": total_time,
                    "summary": summary,
                    "search_tags": search_tags or [],
                    "normalized_ingredients": normalized_ingredients or [],
                    "matching_ingredients": matching_ingredients or [],
                    "missing_ingredients": missing_ingredients[:8],
                    "score": score
                }
            )

        return compact

    def _build_prompt(
        self,
        query: str,
        understanding: dict,
        candidates: list[dict],
        limit: int
    ) -> str:

        return f"""
You are a recipe recommendation reranker.

Your task:
Given a user query, parsed query understanding, and candidate recipes, select the best final recipes.

Rules:
1. Only recommend recipes from the provided candidates.
2. Do not invent recipes.
3. Strictly respect explicit user constraints.
4. If user asks for vegetarian recipes, reject recipes containing meat, chicken, fish, shrimp, pork, beef, tuna, salmon, bacon, or other non-vegetarian ingredients.
5. If user asks for vegan recipes, reject recipes containing meat, fish, dairy, cheese, eggs, honey, or animal products.
6. If user asks for high-protein, prefer recipes tagged high-protein or with protein-rich ingredients.
7. If user asks for quick or under a time limit, prefer lower total_time.
8. If user asks for ingredients, prefer recipes with more matching ingredients.
9. Strictly respect hard dietary constraints such as vegetarian or vegan.
10. If no candidate satisfies all constraints, relax softer constraints first:
   - Relax meal type before relaxing dietary constraints.
   - Relax difficulty before relaxing dietary constraints.
   - Relax time before relaxing dietary constraints.
11. Return closest safe matches from candidates.
12. Return between 1 and {limit} recommendations whenever possible.
13. Only return an empty list if every candidate clearly violates a hard constraint or is completely irrelevant.
14. Return JSON only. No markdown. No explanation outside JSON.

User query:
{query}

Parsed understanding:
{json.dumps(understanding, indent=2)}

Candidate recipes:
{json.dumps(candidates, indent=2)}

Return format:
{{
  "recommendations": [
    {{
      "slug": "recipe-slug",
      "rank": 1,
      "reason": "Short reason why this recipe matches the query."
    }}
  ]
}}

Return at most {limit} recommendations.
""".strip()

    def _parse_json_response(
        self,
        response: str
    ) -> dict:

        response = response.strip()

        response = re.sub(
            r"^```json\s*",
            "",
            response,
            flags=re.IGNORECASE
        )

        response = re.sub(
            r"^```\s*",
            "",
            response
        )

        response = re.sub(
            r"\s*```$",
            "",
            response
        )

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL
        )

        if not match:
            raise ValueError("No JSON object found in LLM response")

        data = json.loads(
            match.group()
        )

        if "recommendations" not in data:
            raise ValueError("Missing recommendations key")

        return data

    def _fallback_recommendations(
        self,
        candidates: list[dict],
        limit: int
    ) -> list[dict]:

        recommendations = []

        for index, item in enumerate(candidates[:limit], start=1):
            recommendations.append(
                {
                    "slug": item["slug"],
                    "rank": index,
                    "reason": "Selected from the highest-ranked search candidates."
                }
            )

        return recommendations