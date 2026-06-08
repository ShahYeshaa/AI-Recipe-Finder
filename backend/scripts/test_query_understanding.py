from app.database.session import SessionLocal
from app.services.query_understanding_service import QueryUnderstandingService


def main():
    db = SessionLocal()

    try:
        service = QueryUnderstandingService(db)

        test_queries = [
            # "What can I make with rice and garlic?",
            "Suggest a healthy vegetarian dinner",
            "I want something quick with chicken",
            # "Show me beginner friendly breakfast recipes",
            "Find Mexican quick recipes",
            "I want high protein dinner under 30 minutes",
            # "Can I make something with chocolate?",
            "Suggest low fat lunch recipes",
            "Easy chicken recipe",
            # "Something with shrimp lemon and butter"
        ]

        for query in test_queries:
            print("\n" + "=" * 70)
            print("Query:", query)
            print("=" * 70)

            result = service.understand_recipe_search_query(query)

            print(result)

    finally:
        db.close()


if __name__ == "__main__":
    main()