# from pinecone import Pinecone, ServerlessSpec
# from sentence_transformers import SentenceTransformer

# from app.database.session import SessionLocal
# from app.models.recipe import Recipe
# from app.core.config import settings
# from app.models.favorite import Favorite
# from app.models.user import User
# # from app.models.interaction import Interaction

# INDEX_NAME = "recipe-finder-index"

# EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# VECTOR_DIMENSION = 384

# BATCH_SIZE = 20

# # ==========================================
# # EMBEDDING MODEL
# # ==========================================

# print("Loading embedding model...")

# model = SentenceTransformer(
#     EMBEDDING_MODEL
# )

# print("Embedding model loaded.")

# pc = Pinecone(
#     api_key=settings.PINECONE_API_KEY
# )

# existing_indexes = pc.list_indexes().names()

# if INDEX_NAME not in existing_indexes:

#     print(f"Creating index: {INDEX_NAME}")

#     pc.create_index(
#         name=INDEX_NAME,
#         dimension=VECTOR_DIMENSION,
#         metric="cosine",
#         spec=ServerlessSpec(
#             cloud="aws",
#             region="us-east-1"
#         )
#     )

# index = pc.Index(
#     INDEX_NAME
# )

# print("Connected to Pinecone.")

# def build_embedding_text(recipe: Recipe) -> str:

#     ingredients = recipe.ingredients or []
#     directions = recipe.directions or []

#     ingredients_text = ", ".join(
#         str(item)
#         for item in ingredients
#     )

#     direction_preview = " ".join(
#         str(item)
#         for item in directions[:4]
#     )

#     return f"""
# Recipe Name: {recipe.recipe_name}

# Cuisine: {recipe.cuisine}

# Meal Type: {recipe.meal_type}

# Total Cooking Time: {recipe.total_time} minutes

# Summary:
# {recipe.summary}

# Ingredients:
# {ingredients_text}

# Cooking Method:
# {direction_preview}
# """

# # ==========================================
# # EMBEDDING GENERATION
# # ==========================================

# def generate_embedding(text: str):

#     embedding = model.encode(
#         text,
#         normalize_embeddings=True
#     )

#     return embedding.tolist()


# # ==========================================
# # MAIN
# # ==========================================

# def main():

#     db = SessionLocal()

#     recipes = (
#         db.query(Recipe)
#         .all()
#     )

#     total = len(recipes)

#     print(f"\nTotal recipes found: {total}")

#     vectors = []

#     recipes_to_commit = []

#     processed = 0

#     skipped = 0

#     for recipe in recipes:

#         try:

#             # ------------------------------
#             # Resume support
#             # ------------------------------

#             if recipe.embedding_id:

#                 skipped += 1

#                 continue

#             embedding_id = (
#                 f"recipe_{recipe.id}_v1"
#             )

#             text = build_embedding_text(
#                 recipe
#             )

#             embedding = generate_embedding(
#                 text
#             )

#             metadata = {
#                 "recipe_id": str(recipe.id),
#                 "slug": recipe.slug,
#                 "recipe_name": recipe.recipe_name,
#                 "cuisine": recipe.cuisine or "",
#                 "meal_type": recipe.meal_type or "",
#                 "total_time": recipe.total_time or 0
#             }

#             vectors.append(
#                 {
#                     "id": embedding_id,
#                     "values": embedding,
#                     "metadata": metadata
#                 }
#             )

#             recipe.embedding_id = embedding_id

#             recipes_to_commit.append(
#                 recipe
#             )

#             # ------------------------------
#             # Batch upload
#             # ------------------------------

#             if len(vectors) >= BATCH_SIZE:

#                 index.upsert(
#                     vectors=vectors
#                 )

#                 db.commit()

#                 processed += len(vectors)

#                 print(
#                     f"Uploaded {processed}/{total}"
#                 )

#                 vectors.clear()

#                 recipes_to_commit.clear()

#         except Exception as e:

#             print(
#                 f"Failed recipe {recipe.id}: {e}"
#             )

#             db.rollback()

#     # ======================================
#     # Final batch
#     # ======================================

#     if vectors:

#         try:

#             index.upsert(
#                 vectors=vectors
#             )

#             db.commit()

#             processed += len(vectors)

#         except Exception as e:

#             print(
#                 f"Final batch failed: {e}"
#             )

#             db.rollback()

#     db.close()

#     print("\n===================================")
#     print("Embedding generation completed")
#     print(f"Processed : {processed}")
#     print(f"Skipped   : {skipped}")
#     print("===================================\n")


# if __name__ == "__main__":
#     main()

from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer

from app.database.session import SessionLocal
from app.models.recipe import Recipe
from app.core.config import settings

INDEX_NAME = "recipe-finder-index"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
VECTOR_DIMENSION = 384
BATCH_SIZE = 20
EMBEDDING_VERSION = "v2"


print("Loading embedding model...")

model = SentenceTransformer(EMBEDDING_MODEL)

print("Embedding model loaded.")

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

existing_indexes = pc.list_indexes().names()

if INDEX_NAME not in existing_indexes:
    print(f"Creating index: {INDEX_NAME}")

    pc.create_index(
        name=INDEX_NAME,
        dimension=VECTOR_DIMENSION,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

index = pc.Index(INDEX_NAME)

print("Connected to Pinecone.")


def build_embedding_text(recipe: Recipe) -> str:

    normalized_ingredients = recipe.normalized_ingredients or []
    search_tags = recipe.search_tags or []

    normalized_ingredients_text = ", ".join(
        str(item)
        for item in normalized_ingredients
    )

    search_tags_text = ", ".join(
        str(tag)
        for tag in search_tags
    )

    return f"""
Recipe Name: {recipe.recipe_name}

Summary:
{recipe.summary or ""}

Cuisine: {recipe.cuisine or ""}

Meal Type: {recipe.meal_type or ""}

Difficulty: {recipe.difficulty or ""}

Total Cooking Time: {recipe.total_time or 0} minutes

Normalized Ingredients:
{normalized_ingredients_text}

Search Tags:
{search_tags_text}
""".strip()


def generate_embedding(text: str):

    embedding = model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def main():

    db = SessionLocal()

    try:
        recipes = db.query(Recipe).all()

        total = len(recipes)

        print(f"\nTotal recipes found: {total}")

        vectors = []
        processed = 0
        skipped = 0

        for recipe in recipes:

            try:
                embedding_id = f"recipe_{recipe.id}_{EMBEDDING_VERSION}"

                if recipe.embedding_id == embedding_id:
                    skipped += 1
                    continue

                text = build_embedding_text(recipe)

                embedding = generate_embedding(text)

                metadata = {
                    "recipe_id": str(recipe.id),
                    "slug": recipe.slug,
                    "recipe_name": recipe.recipe_name,
                    "cuisine": recipe.cuisine or "",
                    "meal_type": recipe.meal_type or "",
                    "difficulty": recipe.difficulty or "",
                    "total_time": recipe.total_time or 0,
                    "search_tags": recipe.search_tags or [],
                    "normalized_ingredients": recipe.normalized_ingredients or []
                }

                vectors.append(
                    {
                        "id": embedding_id,
                        "values": embedding,
                        "metadata": metadata
                    }
                )

                recipe.embedding_id = embedding_id

                if len(vectors) >= BATCH_SIZE:
                    index.upsert(vectors=vectors)

                    db.commit()

                    processed += len(vectors)

                    print(f"Uploaded {processed}/{total}")

                    vectors.clear()

            except Exception as e:
                print(f"Failed recipe {recipe.id}: {e}")
                db.rollback()

        if vectors:
            index.upsert(vectors=vectors)

            db.commit()

            processed += len(vectors)

        print("\n===================================")
        print("Embedding generation completed")
        print(f"Processed : {processed}")
        print(f"Skipped   : {skipped}")
        print("===================================\n")

    finally:
        db.close()


if __name__ == "__main__":
    main()