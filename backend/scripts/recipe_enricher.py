from app.providers.llm.qwen_provider import QwenProvider
import json


class RecipeEnricher:

    def __init__(self):
        self.llm = QwenProvider()

    def enrich_batch(self, recipes: list[dict]) -> list[dict]:

        prompt = self._build_batch_prompt(recipes)

        try:
            response = self.llm.generate(
                prompt=prompt,
                temperature=0.2
            )

            return self._parse(response)

        except Exception as e:
            print(f"[BATCH ENRICH ERROR]: {e}")
            return self._fallback(recipes)

    def _build_batch_prompt(self, recipes):

        formatted = []

        for i, r in enumerate(recipes):
            formatted.append(f"""
Recipe {i+1}:
Name: {r['name']}
Ingredients: {", ".join(r['ingredients'])}
Steps: {" ".join(r['directions'])}
""")

        return f"""

You are a cuisine classification expert as well as food AI system.

Classify the following recipe into ONE cuisine.

Allowed cuisines:

Indian
Chinese
Italian
Mexican
Thai
Japanese
French
Mediterranean
American
Middle Eastern
Korean
Vietnamese
Spanish
Other

For each recipe, return JSON array.

Each item must contain:
Output format : {{
  "cuisine": "...",
  "confidence": 0-1,
  "summary": "1-2 sentences"
}}

Return ONLY JSON array.

Recipes:
{chr(10).join(formatted)}
""".strip()

    def _parse(self, response: str):
        cleaned = response.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned)

    def _fallback(self, recipes):
        return [
            {
                "cuisine": "Other",
                "confidence": 0.0,
                "summary": f"{r['name']} made with {', '.join(r['ingredients'][:5])}"
            }
            for r in recipes
        ]