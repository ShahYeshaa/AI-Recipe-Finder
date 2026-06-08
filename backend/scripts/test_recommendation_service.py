from app.database.session import SessionLocal
from app.models.user import User
from app.models.recipe import Recipe
from app.services.recommendation_service import RecommendationService


def print_recommendations(title, results):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    if not results:
        print("No recommendations found.")
        return

    for index, item in enumerate(results, start=1):
        print(f"\n{index}. {item['recipe_name']}")
        print(f"   Slug: {item['slug']}")
        print(f"   Cuisine: {item['cuisine']}")
        print(f"   Meal Type: {item['meal_type']}")
        print(f"   Difficulty: {item['difficulty']}")
        print(f"   Total Time: {item['total_time']}")
        print(f"   Vegetarian: {item['is_vegetarian']}")
        print(f"   Vegan: {item['is_vegan']}")
        print(f"   Score: {item['score']}")
        print(f"   Reasons: {item['reasons']}")


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()

        if not user:
            print("No user found. Create/register a user first.")
            return

        service = RecommendationService(db)

        personalized = service.get_personalized_recommendations(
            user_id=user.id,
            limit=10
        )

        print_recommendations(
            title=f"Personalized recommendations for user {user.id}",
            results=personalized
        )

        recipe = db.query(Recipe).first()

        if not recipe:
            print("No recipe found.")
            return

        similar = service.get_similar_recipes(
            recipe_slug=recipe.slug,
            limit=10
        )

        print_recommendations(
            title=f"Similar recipes for: {recipe.recipe_name}",
            results=similar
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()