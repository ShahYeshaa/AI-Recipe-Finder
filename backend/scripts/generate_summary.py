from app.providers.qwen_provider import QwenProvider


class RecipeSummaryGenerator:

    def __init__(self):
        self.llm = QwenProvider()

    def generate_summary(
        self,
        recipe_name: str,
        ingredients: list,
        directions: list
    ) -> str:

        prompt = self._build_prompt(
            recipe_name,
            ingredients,
            directions
        )

        try:
            summary = self.llm.generate(
                prompt=prompt,
                temperature=0.2
            )

            return summary.strip()

        except Exception as e:
            print(f"[SUMMARY ERROR] {recipe_name}: {e}")

            return self._fallback_summary(
                recipe_name,
                ingredients
            )

    def _build_prompt(
        self,
        recipe_name: str,
        ingredients: list,
        directions: list
    ) -> str:

        ingredients_text = ", ".join(ingredients[:15])
        steps_text = " ".join(directions[:5])

        return f"""
You are a professional culinary assistant.

Write a short, clear recipe summary (1-2 sentences).

Focus on:
- What the dish is
- Key ingredients
- Cooking style

Recipe Name: {recipe_name}

Ingredients:
{ingredients_text}

Steps:
{steps_text}

Return only the summary. No extra formatting.
""".strip()

    def _fallback_summary(
        self,
        recipe_name: str,
        ingredients: list
    ) -> str:

        return (
            f"{recipe_name} made with "
            f"{', '.join(ingredients[:5])}."
        )