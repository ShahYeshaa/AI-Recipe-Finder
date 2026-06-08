# import json

# import pandas as pd

# from sqlalchemy.orm import Session

# from app.database.session import SessionLocal

# from app.models.recipe import Recipe

# from app.classifiers.cuisine_classifier import CuisineClassifier

# from scripts.helpers import (
#     safe_list,
#     generate_slug,
#     determine_difficulty
# )

# classifier = CuisineClassifier()

# db: Session = SessionLocal()

# df = pd.read_csv(
#     "data/raw/recipes.csv"
# )

# for _, row in df.iterrows():

#     ingredients = safe_list(
#         row["ingredients"]
#     )

#     directions = safe_list(
#         row["directions"]
#     )

#     cuisine_response = (
#         classifier.classify(
#             recipe_name=row["recipe_name"],
#             ingredients=ingredients,
#             directions=directions
#         )
#     )

#     cuisine_data = json.loads(
#         cuisine_response
#     )

#     cuisine = cuisine_data["cuisine"]

#     confidence = cuisine_data[
#         "confidence"
#     ]

#     slug = generate_slug(
#         row["recipe_name"]
#     )

#     difficulty = determine_difficulty(
#         row["total_time"],
#         len(ingredients),
#         len(directions)
#     )

#     recipe = Recipe(

#         recipe_name=row["recipe_name"],

#         slug=slug,

#         prep_time=row["prep_time"],

#         cook_time=row["cook_time"],

#         total_time=row["total_time"],

#         servings=row["servings"],

#         ingredients=ingredients,

#         directions=directions,

#         rating=row["rating"],

#         url=row["url"],

#         cuisine=cuisine,

#         cuisine_confidence=confidence,

#         cuisine_path=row["cuisine_path"],

#         nutrition=row["nutrition"],

#         timing=row["timing"],

#         difficulty=difficulty
#     )

#     db.add(recipe)

#     db.flush()

#     db.commit()
    
# db.close()

# import json
# import pandas as pd

# from sqlalchemy.orm import Session

# from app.database.session import SessionLocal
# from app.models.recipe import Recipe

# from app.classifiers.cuisine_classifier import CuisineClassifier
# from scripts.generate_summary import RecipeSummaryGenerator
# from scripts.helpers import (
#     safe_list,
#     safe_dict,
#     parse_time,
#     generate_slug,
#     determine_difficulty
# )

# summary_generator = RecipeSummaryGenerator()
# classifier = CuisineClassifier()

# db: Session = SessionLocal()

# df = pd.read_csv(
#     "data/raw/recipes.csv"
# )

# recipes = []

# existing_slugs = set()


# for index, row in df.iterrows():

#     try:

#         recipe_name = str(
#             row["recipe_name"]
#         ).strip()

#         if not recipe_name:
#             continue

#         ingredients = safe_list(
#             row["ingredients"]
#         )

#         directions = safe_list(
#             row["directions"]
#         )

#         summary = summary_generator.generate_summary(
#             recipe_name=recipe_name,
#             ingredients=ingredients,
#             directions=directions
#         )

#         nutrition = safe_dict(
#             row["nutrition"]
#         )

#         # timing = safe_dict(
#         #     row["timing"]
#         # )

#         prep_time = parse_time(
#             row["prep_time"]
#         )

#         cook_time = parse_time(
#             row["cook_time"]
#         )

#         total_time = parse_time(
#             row["total_time"]
#         )

#         slug = generate_slug(
#             recipe_name
#         )

#         base_slug = slug

#         counter = 1

#         while slug in existing_slugs:

#             slug = (
#                 f"{base_slug}-{counter}"
#             )

#             counter += 1

#         existing_slugs.add(slug)

#         try:

#             cuisine_data = (
#                 classifier.classify(
#                     recipe_name=recipe_name,
#                     ingredients=ingredients,
#                     directions=directions
#                 )
#             )

#             cuisine = cuisine_data.get(
#                 "cuisine",
#                 "Other"
#             )

#             confidence = float(
#                 cuisine_data.get(
#                     "confidence",
#                     0.0
#                 )
#             )

#         except Exception as e:

#             print(
#                 f"Cuisine classification failed "
#                 f"for '{recipe_name}': {e}"
#             )

#             cuisine = "Other"

#             confidence = 0.0

#         difficulty = (
#             determine_difficulty(
#                 total_time,
#                 len(ingredients),
#                 len(directions)
#             )
#         )

#         recipe = Recipe(

#             recipe_name=recipe_name,

#             slug=slug,

#             prep_time=prep_time,

#             cook_time=cook_time,

#             total_time=total_time,

#             servings=row.get(
#                 "servings"
#             ),

#             ingredients=ingredients,

#             directions=directions,

#             rating=row.get(
#                 "rating"
#             ),

#             url=row.get(
#                 "url"
#             ),

#             cuisine=cuisine,

#             cuisine_confidence=confidence,

#             cuisine_path=row.get(
#                 "cuisine_path"
#             ),

#             nutrition=nutrition,

#             # timing=timing,

#             difficulty=difficulty,

#             summary=summary
#         )

#         recipes.append(recipe)

#         if (index + 1) % 50 == 0:

#             print(
#                 f"Processed "
#                 f"{index + 1}/{len(df)} recipes"
#             )

#     except Exception as e:

#         print(
#             f"Failed recipe {index}: {e}"
#         )


# try:

#     db.bulk_save_objects(
#         recipes
#     )

#     db.commit()

#     print(
#         f"Inserted {len(recipes)} recipes"
#     )

# except Exception as e:

#     db.rollback()

#     print(
#         f"Database error: {e}"
#     )

# finally:

#     db.close()


# import pandas as pd
# from sqlalchemy.orm import Session
# from app.database.session import SessionLocal
# from app.models.recipe import Recipe

# from scripts.recipe_enricher import RecipeEnricher
# from scripts.helpers import (
#     safe_list,
#     safe_dict,
#     parse_time,
#     generate_slug,
#     determine_difficulty
# )

# BATCH_SIZE = 10

# enricher = RecipeEnricher()
# db: Session = SessionLocal()

# df = pd.read_csv("data/raw/recipes.csv")

# recipes_buffer = []
# existing_slugs = set()


# def process_batch(batch_rows):

#     payload = []

#     for row in batch_rows:
#         name = str(row["recipe_name"]).strip()

#         if not name:
#             continue

#         payload.append({
#             "name": name,
#             "ingredients": safe_list(row["ingredients"]),
#             "directions": safe_list(row["directions"]),
#             "row": row
#         })

#     enriched = enricher.enrich_batch(payload)

#     results = []

#     for i, item in enumerate(payload):
#         row = item["row"]
#         e = enriched[i]

#         recipe_name = item["name"]
#         ingredients = item["ingredients"]
#         directions = item["directions"]

#         slug = generate_slug(recipe_name)
#         base_slug = slug
#         counter = 1

#         while slug in existing_slugs:
#             slug = f"{base_slug}-{counter}"
#             counter += 1

#         existing_slugs.add(slug)

#         prep_time = parse_time(row["prep_time"])
#         cook_time = parse_time(row["cook_time"])
#         total_time = parse_time(row["total_time"])

#         recipe = Recipe(
#             recipe_name=recipe_name,
#             slug=slug,

#             prep_time=prep_time,
#             cook_time=cook_time,
#             total_time=total_time,

#             servings=row.get("servings"),
#             ingredients=ingredients,
#             directions=directions,

#             rating=row.get("rating"),
#             url=row.get("url"),

#             cuisine=e.get("cuisine", "Other"),
#             cuisine_confidence=float(e.get("confidence", 0.0)),

#             nutrition=safe_dict(row["nutrition"]),
#             difficulty=determine_difficulty(
#                 total_time,
#                 len(ingredients),
#                 len(directions)
#             ),

#             summary=e.get("summary", "")
#         )

#         results.append(recipe)

#     return results


# # 🚀 MAIN LOOP (batch processing)
# for i in range(0, len(df), BATCH_SIZE):

#     batch = df.iloc[i:i + BATCH_SIZE].to_dict("records")

#     try:
#         recipes = process_batch(batch)
#         recipes_buffer.extend(recipes)

#         print(f"Processed batch {i}-{i+BATCH_SIZE}")

#         # 💾 periodic flush to DB (important)
#         if len(recipes_buffer) >= 100:
#             db.bulk_save_objects(recipes_buffer)
#             db.commit()
#             recipes_buffer = []

#     except Exception as e:
#         print(f"Batch failed {i}: {e}")


# # final flush
# try:
#     if recipes_buffer:
#         db.bulk_save_objects(recipes_buffer)
#         db.commit()

#     print("DONE INSERTING")

# except Exception as e:
#     db.rollback()
#     print(f"DB error: {e}")

# finally:
#     db.close()


import pandas as pd
from sqlalchemy.orm import Session
from concurrent.futures import ThreadPoolExecutor

from app.database.session import SessionLocal
from app.models.recipe import Recipe
from scripts.generate_slugs import generate_slug
# from scripts.recipe_enricher import RecipeEnricher
from scripts.helpers import (
    safe_list,
    parse_time,
    determine_difficulty,
    parse_nutrition_row
)

# # ---------------- CONFIG ----------------
# BATCH_SIZE = 100
# MAX_WORKERS = 10

# enricher = RecipeEnricher()
# db: Session = SessionLocal()

# # load ONCE (important)
# df = pd.read_csv("data/raw/recipes.csv")
# df_cleaned = df.dropna()
# records = df_cleaned.to_dict("records")

# existing_slugs = set()
# slug_counts = {}

# # ---------------- PARALLEL ENRICHMENT ----------------
# def enrich_single(item):
#     return enricher.enrich_single(item)

# def enrich_batch_parallel(payload):
#     with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
#         return list(executor.map(enrich_single, payload))

# # ---------------- PROCESS BATCH ----------------
# def process_batch(batch_rows):

#     payload = []

#     for row in batch_rows:
#         name = str(row.get("recipe_name", "")).strip()
#         if not name:
#             continue

#         payload.append({
#             "name": name,
#             "ingredients": safe_list(row.get("ingredients")),
#             "directions": safe_list(row.get("directions")),
#             "row": row
#         })

#     # 🔥 PARALLEL LLM CALL
#     # enriched = enrich_batch_parallel(payload)
#     enriched = enricher.enrich_batch(payload)

#     results = []

#     for item, e in zip(payload, enriched):

#         row = item["row"]
#         recipe_name = item["name"]

#         ingredients = item["ingredients"]
#         directions = item["directions"]

#         # ---------------- slug optimization ----------------
#         base_slug = generate_slug(recipe_name)
#         count = slug_counts.get(base_slug, 0)

#         slug = base_slug if count == 0 else f"{base_slug}-{count}"
#         slug_counts[base_slug] = count + 1

#         existing_slugs.add(slug)

#         # ---------------- time parsing ----------------
#         prep_time = parse_time(row.get("prep_time")) or 0
#         cook_time = parse_time(row.get("cook_time")) or 0
#         total_time = parse_time(row.get("total_time")) or 0

#         results.append({
#             "id": row.get("id"),  # if present, else auto-generate in DB
#             "recipe_name": recipe_name,
#             "slug": slug,

#             "prep_time": prep_time,
#             "cook_time": cook_time,
#             "total_time": total_time,

#             "servings": row.get("servings") or 0,
#             "ingredients": ingredients,
#             "directions": directions,

#             "rating": row.get("rating") or 0,
#             "url": row.get("url"),

#             "cuisine": e.get("cuisine", "Other"),
#             "cuisine_confidence": float(e.get("confidence", 0.0)),

#             "nutrition": safe_dict(row.get("nutrition")),
#             "difficulty": determine_difficulty(
#                 total_time,
#                 len(ingredients),
#                 len(directions)
#             ),

#             "summary": e.get("summary", "")
#         })

#     return results

# # ---------------- MAIN PIPELINE ----------------
# try:
#     buffer = []

#     for i in range(0, len(records), BATCH_SIZE):

#         batch = records[i:i + BATCH_SIZE]

#         try:
#             processed = process_batch(batch)
#             buffer.extend(processed)

#             print(f"Processed batch {i}-{i + BATCH_SIZE}")

#             # 🔥 FAST DB FLUSH
#             if len(buffer) >= 100:

#                 db.bulk_insert_mappings(Recipe, buffer)
#                 db.commit()
#                 buffer = []

#         except Exception as e:
#             db.rollback()
#             print(f"Batch failed {i}: {e}")

#     # final flush
#     if buffer:
#         db.bulk_insert_mappings(Recipe, buffer)
#         db.commit()

#     print("✅ DONE INSERTING (FAST MODE)")

# except Exception as e:
#     db.rollback()
#     print(f"FATAL ERROR: {e}")

# finally:
#     db.close()

db: Session = SessionLocal()

# df = pd.read_csv("data/cleaned/unique_recipes.csv")
df = pd.read_csv("data/cleaned/balanced_80_recipes.csv")


recipes = []
existing_slugs = set()


for index, row in df.iterrows():

    try:

        recipe_name = str(row.get("recipe_name", "")).strip()
        if not recipe_name:
            continue

        ingredients = safe_list(row.get("ingredients"))
        directions = safe_list(row.get("directions"))

        # skip invalid rows
        if not ingredients or not directions:
            continue

        nutrition = parse_nutrition_row(row.get("nutrition"))

        prep_time = parse_time(row.get("prep_time"))
        cook_time = parse_time(row.get("cook_time"))
        total_time = parse_time(row.get("total_time"))

        slug = generate_slug(recipe_name)
        base_slug = slug
        counter = 1

        while slug in existing_slugs:
            slug = f"{base_slug}-{counter}"
            counter += 1

        existing_slugs.add(slug)

        difficulty = determine_difficulty(
            total_time,
            len(ingredients),
            len(directions)
        )

        recipe = Recipe(

            recipe_name=recipe_name,
            slug=slug,

            prep_time=prep_time,
            cook_time=cook_time,
            total_time=total_time,

            servings=row.get("servings"),

            ingredients=ingredients,
            directions=directions,

            rating=row.get("rating"),
            url=row.get("url"),

            cuisine=None,
            meal_type=None,
            cuisine_confidence=None,
            cuisine_path=row.get("cuisine_path"),
            nutrition=nutrition,

            summary=None,
            embedding_id=None,

            difficulty=difficulty
        )

        recipes.append(recipe)

        if (index + 1) % 50 == 0:
            print(f"Processed {index + 1}/{len(df)} recipes")

    except Exception as e:
        print(f"Failed recipe {index}: {e}")


try:
    db.bulk_save_objects(recipes)
    db.commit()

    print(f"Inserted {len(recipes)} recipes successfully")

except Exception as e:
    db.rollback()
    print(f"Database error: {e}")

finally:
    db.close()