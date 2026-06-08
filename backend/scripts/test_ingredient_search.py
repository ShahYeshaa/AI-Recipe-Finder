from app.database.session import SessionLocal
from app.models.user import User
from app.services.search_service import SearchService


def print_results(title, results):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    if not results:
        print("No matching recipes found.")
        return

    for index, item in enumerate(results, start=1):
        print(f"\n{index}. {item['recipe_name']}")
        print(f"   Slug: {item['slug']}")
        print(f"   Cuisine: {item['cuisine']}")
        print(f"   Meal Type: {item['meal_type']}")
        print(f"   Difficulty: {item['difficulty']}")
        print(f"   Total Time: {item['total_time']} minutes")
        print(f"   Match %: {item['match_percentage']}")
        print(f"   Score: {item['match_score']}")
        print(f"   Matching Ingredients: {item['matching_ingredients']}")
        print(f"   Missing Ingredients: {item['missing_ingredients'][:10]}")


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()
        service = SearchService(db)

        test_cases = [
            # ["rice", "garlic"],
            # ["chicken", "garlic"],
            # ["tomato", "onion"],
            # ["banana", "egg", "flour"],
            # ["shrimp", "lemon", "butter"],
            # ["rice and garlic"],
            # ["chicken, rice, garlic"]
            # ["apple", "pie"],
            # ["chocolate","flour","butter"],
            # ["chocolate"]
            ["pepper"]

        ]

        print("\nTesting anonymous ingredient searches...")

        for ingredients in test_cases:
            results = service.search_by_ingredients(
                ingredients=ingredients,
                current_user=None,
                limit=10
            )

            print_results(
                title=f"Anonymous ingredients: {ingredients}",
                results=results
            )

        if user:
            print("\n\nTesting authenticated ingredient searches...")
            print(f"Using user: {user.id}")

            for ingredients in test_cases:
                results = service.search_by_ingredients(
                    ingredients=ingredients,
                    current_user=user,
                    limit=10
                )

                print_results(
                    title=f"Authenticated ingredients: {ingredients}",
                    results=results
                )
        else:
            print("\nNo user found. Skipping authenticated tests.")

    finally:
        db.close()


if __name__ == "__main__":
    main()