from app.database.session import SessionLocal
from app.models.user import User
from app.models.recipe import Recipe
from app.services.search_log_service import SearchLogService
from app.services.preference_service import PreferenceService


def main():
    db = SessionLocal()

    try:
        user = db.query(User).first()
        recipe = db.query(Recipe).first()

        if not user:
            print("No user found. Create a user first.")
            return

        if not recipe:
            print("No recipe found. Load recipes first.")
            return

        print("User:")
        print(user.id, type(user.id))

        print("\nRecipe:")
        print(recipe.id, recipe.recipe_name)

        search_service = SearchLogService(db)
        preference_service = PreferenceService(db)

        print("\n--- Test 1: Anonymous search log ---")
        result_1 = search_service.log_search(
            query="Quick Chicken Dinner",
            user_id=None
        )
        print(result_1)

        print("\n--- Test 2: Same anonymous search again ---")
        result_2 = search_service.log_search(
            query=" quick chicken dinner ",
            user_id=None
        )
        print(result_2)

        print("\n--- Test 3: Authenticated search log ---")
        result_3 = search_service.log_search(
            query="Healthy vegetarian dinner",
            user_id=user.id
        )
        print(result_3)

        print("\n--- Test 4: Preference from search query ---")
        result_4 = preference_service.update_from_search_query(
            user_id=user.id,
            query="Healthy vegetarian dinner"
        )
        print("Updated preference rows:", len([x for x in result_4 if x]))

        print("\n--- Test 5: Preference from recipe view ---")
        result_5 = preference_service.update_from_recipe_view(
            user_id=user.id,
            recipe=recipe
        )
        print("Updated preference rows:", len([x for x in result_5 if x]))

        print("\n--- Test 6: Preference from favorite added ---")
        result_6 = preference_service.update_from_favorite_added(
            user_id=user.id,
            recipe=recipe
        )
        print("Updated preference rows:", len([x for x in result_6 if x]))

        print("\n--- Test 7: Preference from favorite removed ---")
        result_7 = preference_service.update_from_favorite_removed(
            user_id=user.id,
            recipe=recipe
        )
        print("Updated preference rows:", len([x for x in result_7 if x]))

        print("\n--- Final user preferences ---")
        preferences = preference_service.get_user_preferences(user.id)

        for pref in preferences[:20]:
            print(pref)

    finally:
        db.close()


if __name__ == "__main__":
    main()