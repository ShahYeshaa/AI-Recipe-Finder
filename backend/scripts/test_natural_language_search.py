from app.database.session import SessionLocal
from app.models.user import User
from app.services.search_service import SearchService


def print_results(response):
    print("\n" + "=" * 70)
    print("Query:", response["query"])
    print("Intent:", response["understanding"]["intent"])
    print("Understanding:", response["understanding"])
    print("=" * 70)

    results = response["results"]

    if not results:
        print("No results found.")
        return

    for index, item in enumerate(results, start=1):
        print(f"\n{index}. {item.get('recipe_name')}")
        print(f"   Slug: {item.get('slug')}")
        print(f"   Cuisine: {item.get('cuisine')}")
        print(f"   Meal Type: {item.get('meal_type')}")
        print(f"   Difficulty: {item.get('difficulty')}")
        print(f"   Total Time: {item.get('total_time')}")
        print(f"   Score: {item.get('combined_score') or item.get('score') or item.get('match_score')}")

        if "matching_ingredients" in item:
            print(f"   Matching Ingredients: {item.get('matching_ingredients')}")
            print(f"   Missing Ingredients: {item.get('missing_ingredients')[:8]}")

        if "matched_filters" in item:
            print(f"   Matched Filters: {item.get('matched_filters')}")

        if "search_modes" in item:
            print(f"   Search Modes: {item.get('search_modes')}")


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()
        service = SearchService(db)

        queries = [
            # "What can I make with rice and garlic?",
            "Suggest a healthy vegetarian dinner",
            "I want something quick with chicken",
            "Show me beginner friendly breakfast recipes",
            "Find Mexican quick recipes",
            "I want high protein dinner under 30 minutes",
            "Can I make something with chocolate?",
            "Suggest low fat lunch recipes",
            "Easy chicken recipe",
            # "Something with shrimp lemon and butter"
        ]

        print("\nTesting anonymous natural language search...")

        for query in queries:
            response = service.search_from_query(
                query=query,
                current_user=None,
                limit=10
            )

            print_results(response)

        if user:
            print("\n\nTesting authenticated natural language search...")
            print(f"Using user: {user.id}")

            for query in queries:
                response = service.search_from_query(
                    query=query,
                    current_user=user,
                    limit=10
                )

                print_results(response)

        else:
            print("\nNo user found. Skipping authenticated tests.")

    finally:
        db.close()


if __name__ == "__main__":
    main()