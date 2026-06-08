import json
import re
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.recipe import Recipe
from app.providers.llm.qwen_provider import QwenProvider


FIELDS = [
    "is_vegetarian",
    "is_vegan",
    "contains_meat",
    "contains_seafood",
    "contains_dairy",
    "contains_egg"
]


class DietaryMetadataBackfill:

    def __init__(self):
        self.llm = QwenProvider()

    def build_prompt(self, recipe: Recipe) -> str:
        return f"""
You are a strict dietary classification expert.

Classify this recipe using ONLY the provided recipe data.
Do not rely only on the examples. Classify any ingredient that comes from an animal's body as meat/seafood/non-vegetarian.
Return JSON only.

Fields to return:
- is_vegetarian: boolean
- is_vegan: boolean
- contains_meat: boolean
- contains_seafood: boolean
- contains_dairy: boolean
- contains_egg: boolean

Classification rules:

1. Vegetarian means:
   - No meat
   - No chicken
   - No beef
   - No pork
   - No lamb
   - No turkey
   - No fish
   - No seafood
   - No meat broth or stock or any non-vegetarian food

2. Vegan means:
   - Vegetarian
   - No dairy
   - No eggs
   - No honey
   - No animal-derived ingredients

3. Meat includes but is not limited to:
   chicken, beef, pork, lamb, turkey, bacon, ham, sausage, duck, goose,
   venison, rabbit, goat, mutton, liver, organ meat, gelatin,
   meatballs, meat broth, chicken broth, chicken stock, beef broth.

4. Seafood includes but is not limited to:
   fish, salmon, tuna, shrimp, prawns, crab, lobster, anchovy,
   sardines, cod, tilapia, trout, shellfish, scallops, mussels,
   clams, oysters, calamari, squid, octopus, fish sauce,
   oyster sauce, seafood stock.

5. If an ingredient is any animal flesh, poultry, meat product, meat stock,
   seafood, fish, shellfish, or seafood-derived sauce, then:
   contains_meat or contains_seafood must be true.
   is_vegetarian must be false.
   is_vegan must be false.

6. Dairy includes but is not limited to:
   milk, cheese, butter, cream, yogurt, yoghurt, sour cream,
   buttermilk, half and half, heavy cream, parmesan, cheddar,
   mozzarella, goat cheese, cream cheese, ghee, paneer.

7. Egg includes but is not limited to:
   egg, eggs, egg yolk, egg white, mayonnaise.

8. If contains_meat or contains_seafood is true:
   is_vegetarian must be false.
   is_vegan must be false.

9. If contains_dairy or contains_egg is true:
   is_vegan must be false.

10. If no meat, no seafood, no dairy, no egg, and no honey:
   is_vegetarian should be true.
   is_vegan should be true.

11. If no meat and no seafood, but dairy or egg exists:
   is_vegetarian should be true.
   is_vegan should be false.

When unsure whether an ingredient is animal-derived, be conservative:
- If it appears to be meat, seafood, stock, broth, gelatin, or animal-derived sauce, mark the relevant contains_* field true.
- Do not classify a recipe as vegetarian or vegan unless all ingredients are compatible.

Recipe Name:
{recipe.recipe_name}

Summary:
{recipe.summary}

Original Ingredients:
{json.dumps(recipe.ingredients, indent=2)}

Normalized Ingredients:
{json.dumps(recipe.normalized_ingredients, indent=2)}

Return exactly this JSON format:

{{
  "is_vegetarian": true,
  "is_vegan": false,
  "contains_meat": false,
  "contains_seafood": false,
  "contains_dairy": true,
  "contains_egg": false
}}
""".strip()

    def parse_response(self, response: str) -> dict:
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

        data = json.loads(match.group())

        cleaned = {}

        for field in FIELDS:
            value = data.get(field)

            if not isinstance(value, bool):
                raise ValueError(f"{field} must be boolean")

            cleaned[field] = value

        cleaned = self.apply_consistency_rules(cleaned)

        return cleaned

    def apply_consistency_rules(self, data: dict) -> dict:
        if data["contains_meat"] or data["contains_seafood"]:
            data["is_vegetarian"] = False
            data["is_vegan"] = False

        if data["contains_dairy"] or data["contains_egg"]:
            data["is_vegan"] = False

        if data["is_vegan"]:
            data["is_vegetarian"] = True

        return data

    def classify(self, recipe: Recipe) -> dict:
        prompt = self.build_prompt(recipe)

        response = self.llm.generate(
            prompt=prompt,
            temperature=0.0
        )

        return self.parse_response(response)


def run():
    db: Session = SessionLocal()
    classifier = DietaryMetadataBackfill()

    try:
        recipes = db.query(Recipe).all()

        total = len(recipes)

        print(f"\nFound {total} recipes\n")

        for index, recipe in enumerate(recipes, start=1):
            try:
                print(f"[{index}/{total}] {recipe.recipe_name}")

                result = classifier.classify(recipe)

                # Only these fields are updated.
                recipe.is_vegetarian = result["is_vegetarian"]
                recipe.is_vegan = result["is_vegan"]
                recipe.contains_meat = result["contains_meat"]
                recipe.contains_seafood = result["contains_seafood"]
                recipe.contains_dairy = result["contains_dairy"]
                recipe.contains_egg = result["contains_egg"]

                db.commit()

                print("✓ Updated:", result)

            except Exception as e:
                db.rollback()
                print(f"✗ Failed: {recipe.recipe_name} | {e}")

    finally:
        db.close()


if __name__ == "__main__":
    run()