from app.database.session import SessionLocal
from app.models.user import User
from app.services.search_service import SearchService


def print_results(title, results):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    if not results:
        print("No results found.")
        return

    for index, recipe in enumerate(results, start=1):
        print(f"\n{index}. {recipe.recipe_name}")
        print(f"   Slug: {recipe.slug}")
        print(f"   Cuisine: {recipe.cuisine}")
        print(f"   Meal Type: {recipe.meal_type}")
        print(f"   Difficulty: {recipe.difficulty}")
        print(f"   Total Time: {recipe.total_time}")
        print(f"   Tags: {recipe.search_tags}")
        print(f"   Ingredients: {recipe.normalized_ingredients}")


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()

        service = SearchService(db)

        test_queries = [
            "chicken dinner",
            "quick breakfast",
            "healthy vegetarian dinner",
            "high protein meal",
            "rice and garlic",
            "easy beginner recipe"
        ]

        print("\nTesting anonymous searches...")

        for query in test_queries:
            results = service.search(
                query=query,
                current_user=None,
                top_k=10
            )

            print_results(
                title=f"Anonymous query: {query}",
                results=results
            )

        if user:
            print("\n\nTesting authenticated searches...")
            print(f"Using user: {user.id}")

            for query in test_queries:
                results = service.search(
                    query=query,
                    current_user=user,
                    top_k=10
                )

                print_results(
                    title=f"Authenticated query: {query}",
                    results=results
                )
        else:
            print("\nNo user found, skipping authenticated search tests.")

    finally:
        db.close()


if __name__ == "__main__":
    main()