from sqlalchemy.orm import Session

from app.database.session import SessionLocal

from app.models.recipe import Recipe
import json
import re
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
# import helper functions here

ALLOWED_TAGS = [
    "quick",
    "moderate",
    "long-cook",

    "easy",
    "medium",
    "hard",

    "vegetarian",
    "vegan",

    "high-protein",
    "low-carb",
    "low-fat",
    "high-fiber",
    "low-sodium",

    "healthy",
    "comfort-food",
    "meal-prep",
    "party-food",

    "beginner-friendly",
    "family-friendly",
    "kid-friendly",

    "breakfast",
    "lunch",
    "dinner",
    "snack"
]

def build_prompt(recipe):

    return f"""
You are a culinary metadata expert.

Your job is to generate:

1. normalized_ingredients
2. search_tags

RULES FOR normalized_ingredients:

- Extract only ingredient names.
- Remove quantities.
- Remove units.
- Remove preparation words.

Examples:

"2 tbsp olive oil" -> "olive oil"
"500g chicken breast" -> "chicken"
"1 onion, chopped" -> "onion"

RULES FOR search_tags:

ONLY use tags from this list:

quick
moderate
long-cook

easy
medium
hard

vegetarian
vegan

healthy
comfort-food
meal-prep
party-food

beginner-friendly
family-friendly
kid-friendly

breakfast
lunch
dinner
snack

DO NOT create new tags.

Meal type should always be included.

Return JSON ONLY.

Recipe Name:
{recipe.recipe_name}

Cuisine:
{recipe.cuisine}

Meal Type:
{recipe.meal_type}

Difficulty:
{recipe.difficulty}

Summary:
{recipe.summary}

Ingredients:
{recipe.ingredients}

Directions:
{recipe.directions}

Total Time:
{recipe.total_time}

Output format:

{{
  "normalized_ingredients": [
    "ingredient1",
    "ingredient2"
  ],
  "search_tags": [
    "quick",
    "easy",
    "dinner"
  ]
}}
"""

def nutrition_tags(nutrition: dict | None) -> list[str]:

    tags = []

    if not nutrition:
        return tags

    try:

        protein = nutrition.get("Protein", [None])[0]
        carbs = nutrition.get("Total Carbohydrate", [None])[0]
        fat = nutrition.get("Total Fat", [None])[0]
        fiber = nutrition.get("Dietary Fiber", [None])[0]
        sodium = nutrition.get("Sodium", [None])[0]

        def extract_number(value):

            if not value:
                return None

            value = str(value)

            digits = ""

            for c in value:
                if c.isdigit() or c == ".":
                    digits += c

            return float(digits) if digits else None

        protein = extract_number(protein)
        carbs = extract_number(carbs)
        fat = extract_number(fat)
        fiber = extract_number(fiber)
        sodium = extract_number(sodium)

        if protein and protein >= 20:
            tags.append("high-protein")

        if carbs is not None and carbs <= 20:
            tags.append("low-carb")

        if fat is not None and fat <= 10:
            tags.append("low-fat")

        if fiber is not None and fiber >= 5:
            tags.append("high-fiber")

        if sodium is not None and sodium <= 140:
            tags.append("low-sodium")

    except Exception:
        pass

    return tags

def parse_response(content):

    content = content.strip()

    match = re.search(
        r"\{.*\}",
        content,
        re.DOTALL
    )

    if not match:
        raise ValueError("No JSON found")

    return json.loads(match.group())

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(min=2, max=10)
)
def call_qwen(prompt):

    response = requests.post(
        "http://192.168.1.124:11434/api/chat",
        json={
            "model": "qwen3-coder:30b",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()["message"]["content"]

def run():

    db: Session = SessionLocal()

    try:

        recipes = (
            db.query(Recipe)
            .all()
        )

        total = len(recipes)

        print(f"\nFound {total} recipes\n")

        for idx, recipe in enumerate(recipes, start=1):

            try:

                print(
                    f"[{idx}/{total}] "
                    f"{recipe.recipe_name}"
                )

                prompt = build_prompt(recipe)

                raw = call_qwen(prompt)

                result = parse_response(raw)

                normalized_ingredients = result.get(
                    "normalized_ingredients",
                    []
                )

                llm_tags = result.get(
                    "search_tags",
                    []
                )

                auto_tags = nutrition_tags(
                    recipe.nutrition
                )

                final_tags = sorted(
                    set(
                        llm_tags +
                        auto_tags
                    )
                )

                recipe.normalized_ingredients = (
                    normalized_ingredients
                )

                recipe.search_tags = final_tags

                db.commit()

                print(
                    "✓ Updated"
                )

            except Exception as e:

                db.rollback()

                print(
                    f"✗ Failed: {e}"
                )

    finally:

        db.close()


if __name__ == "__main__":
    run()