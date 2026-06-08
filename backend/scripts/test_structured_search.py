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
        print(f"   Tags: {item['search_tags']}")
        print(f"   Matched Filters: {item['matched_filters']}")
        print(f"   Score: {item['score']}")


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()
        service = SearchService(db)

        test_cases = [
            {
                "title": "High-protein dinner",
                "meal_types": ["Dinner"],
                "tags": ["high-protein"]
            },
            {
                "title": "Beginner-friendly breakfast",
                "meal_types": ["Breakfast"],
                "tags": ["beginner-friendly"]
            },
            {
                "title": "Mexican quick recipes",
                "cuisines": ["Mexican"],
                "tags": ["quick"]
            },
            {
                "title": "Easy healthy lunch",
                "meal_types": ["Lunch"],
                "difficulties": ["Easy"],
                "tags": ["healthy"]
            },
            {
                "title": "Low-fat vegetarian recipes",
                "tags": ["low-fat", "vegetarian"]
            },
            {
                "title": "Quick dinner under 30 minutes",
                "meal_types": ["Dinner"],
                "tags": ["quick"],
                "max_total_time": 30
            }
        ]

        print("\nTesting anonymous structured searches...")

        for case in test_cases:
            results = service.search_by_filters(
                cuisines=case.get("cuisines"),
                meal_types=case.get("meal_types"),
                difficulties=case.get("difficulties"),
                tags=case.get("tags"),
                max_total_time=case.get("max_total_time"),
                current_user=None,
                limit=10
            )

            print_results(
                title=f"Anonymous: {case['title']}",
                results=results
            )

        if user:
            print("\n\nTesting authenticated structured searches...")
            print(f"Using user: {user.id}")

            for case in test_cases:
                results = service.search_by_filters(
                    cuisines=case.get("cuisines"),
                    meal_types=case.get("meal_types"),
                    difficulties=case.get("difficulties"),
                    tags=case.get("tags"),
                    max_total_time=case.get("max_total_time"),
                    current_user=user,
                    limit=10
                )

                print_results(
                    title=f"Authenticated: {case['title']}",
                    results=results
                )
        else:
            print("\nNo user found. Skipping authenticated tests.")

    finally:
        db.close()


if __name__ == "__main__":
    main()