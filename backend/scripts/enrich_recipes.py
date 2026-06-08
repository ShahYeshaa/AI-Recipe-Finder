import requests
import json
import time
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.recipe import Recipe


LLM_URL = "http://192.168.1.124:11434/api/chat"
TIMEOUT = 300
MAX_RETRIES = 3


# -------------------------
# LLM CALL
# -------------------------
def call_llm(prompt: str):
    payload = {
        "model": "qwen3-coder:30b",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "stream":False
    }

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(
                LLM_URL,
                json=payload,
                timeout=TIMEOUT
            )

            response.raise_for_status()
            data = response.json()

            content = data["message"]["content"]
            return content

        except requests.exceptions.Timeout:
            print(f"⏳ Timeout retry {attempt + 1}/{MAX_RETRIES}")
            time.sleep(2)

        except Exception as e:
            print(f"❌ LLM error: {e}")
            return None

    return None


# -------------------------
# PROMPT BUILDER
# -------------------------
# def build_prompt(recipe: Recipe):
#     return f"""
# You are a food classification assistant.

# Given a recipe, return ONLY valid JSON with no extra text.

# Fields:
# - cuisine: one of [Indian, Chinese, Italian, Mexican, Mediterranean, American, Thai, Japanese, Korean, Other]
# - cuisine_confidence: float between 0 and 1
# - meal_type: one of [Breakfast, Lunch, Dinner, Snacks, Other]
# - summary: 1-2 line short description of the recipe

# Rules:
# - meal_type must be from allowed list only
# - cuisine must be from allowed list only and based on cuisine path
# - summary must be concise and helpful
# - no markdown, no explanation, only JSON

# Recipe:
# Name: {recipe.recipe_name}
# Ingredients: {recipe.ingredients}
# Directions: {recipe.directions}
# Total Time: {recipe.total_time}
# """


# def build_prompt(recipe: Recipe):
#     return f"""
# You are a food classification and recipe summarization expert.

# You must return ONLY valid JSON. No explanation, no markdown.

# You will use BOTH:
# - recipe content (name, ingredients, directions, time)
# - cuisine_path (important hint for cuisine classification)

# ---

# FIELDS TO RETURN:

# 1. cuisine:
# Choose from:
# [Indian, Chinese, Italian, Mexican, Mediterranean, American, Thai, Japanese, Korean, Other]

# IMPORTANT:
# Cuisine_path may contain indirect hints. Use it along with recipe content to decide the correct cuisine.

# ---

# 2. cuisine_confidence:
# Float between 0 and 1 representing confidence in cuisine prediction.

# ---

# 3. meal_type:
# Choose ONLY from:
# [Breakfast, Lunch, Dinner, Snacks, Other]

# ---

# 4. summary:
# A short 1-2 line human-friendly description.

# MUST follow this style:
# Example:
# "Quick and beginner-friendly chicken recipe that can be prepared in under 25 minutes using common pantry ingredients."

# ---

# RULES:
# - Output must be valid JSON only
# - No extra text
# - No markdown
# - No comments
# - Keep summary simple and useful
# - Be consistent and deterministic

# ---

# RECIPE INPUT:

# Name: {recipe.recipe_name}
# Cuisine Path Hint: {recipe.cuisine_path}
# Ingredients: {recipe.ingredients}
# Directions: {recipe.directions}
# Total Time: {recipe.total_time}
# """


def build_prompt(recipe):
    return f"""
You are a highly accurate food classification system.

Your job is to classify cuisine, meal type, and generate a summary based on recipe data.

You MUST be strict, logical, and evidence-based. Do NOT guess randomly.

---

INPUT DATA:
Name: {recipe.recipe_name}
Cuisine Path Hint: {recipe.cuisine_path}
Ingredients: {recipe.ingredients}
Directions: {recipe.directions}
Total Time: {recipe.total_time}

---

STEP-BY-STEP THINKING (DO NOT OUTPUT THIS):
1. Analyze ingredients carefully (primary signal)
2. Check cuisine_path hint (secondary signal)
3. Validate with cooking style and spices used
4. Then decide final cuisine

---

🚨 STRICT RULES:

1. NEVER default to "American"
   - Only use "American" if recipe clearly represents American cuisine (e.g. burgers, pancakes, mac & cheese, BBQ)

2. DO NOT overuse "Other"
   - Use ONLY when cuisine is truly unidentifiable

3. If unsure between two cuisines:
   → choose the one with stronger ingredient alignment

4. Cuisine_path MUST influence decision but NOT override ingredients blindly

---

VALID CUISINES (choose ONLY one):
[Indian, Chinese, Italian, Mexican, Mediterranean, American, Thai, Japanese, Korean, Moroccan, Middle Eastern, Other]

---

MEAL TYPE (STRICT):
[Breakfast, Lunch, Dinner, Snacks, Other]

---

OUTPUT FORMAT (STRICT JSON ONLY):

{{
  "cuisine": "",
  "cuisine_confidence": 0.0,
  "meal_type": "",
  "summary": ""
}}

---

SUMMARY RULE:
Write a natural human-friendly description.

Example:
"Quick and beginner-friendly chicken recipe that can be prepared in under 25 minutes using common pantry ingredients."

---

QUALITY CHECK BEFORE FINAL ANSWER:
- Did I avoid defaulting to American?
- Did I use ingredients as primary signal?
- Is cuisine consistent with spices and cooking style?

Return ONLY JSON.
"""

# -------------------------
# PARSE RESPONSE
# -------------------------
def parse_response(content: str):
    try:
        return json.loads(content)
    except Exception:
        return None


# -------------------------
# MAIN PROCESS
# -------------------------
def enrich_recipes():
    db: Session = SessionLocal()

    try:
        recipes = (
            db.query(Recipe)
            .filter(Recipe.cuisine == None)
            .limit(80)
            .all()
        )

        print(f"Found {len(recipes)} recipes to enrich")

        for idx, recipe in enumerate(recipes):

            print(f"\n🔄 Processing {idx + 1}/{len(recipes)}: {recipe.recipe_name}")

            prompt = build_prompt(recipe)
            content = call_llm(prompt)

            if not content:
                print("⚠️ Skipping due to LLM failure")
                continue

            parsed = parse_response(content)

            if not parsed:
                print("⚠️ Invalid JSON response, skipping")
                continue

            # validate required keys
            required_keys = ["cuisine", "cuisine_confidence", "meal_type", "summary"]

            if not all(k in parsed for k in required_keys):
                print("⚠️ Missing keys, skipping update")
                continue

            try:
                recipe.cuisine = parsed["cuisine"]
                recipe.cuisine_confidence = float(parsed["cuisine_confidence"])
                recipe.meal_type = parsed["meal_type"]
                recipe.summary = parsed["summary"]

                db.add(recipe)
                db.commit()

                print("✅ Updated successfully")

            except Exception as e:
                db.rollback()
                print(f"❌ DB update failed: {e}")

            time.sleep(1)  # avoid rate limit

    finally:
        db.close()


if __name__ == "__main__":
    enrich_recipes()