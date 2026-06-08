from datetime import datetime, timezone, timedelta

from app.database.session import SessionLocal
from app.models.user import User
from app.models.recipe import Recipe
from app.models.interaction import Interaction
from app.services.interaction_service import InteractionService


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
        print(recipe.id, type(recipe.id))

        service = InteractionService(db)

        print("\n--- Test 1: First view ---")
        result_1 = service.track_view(
            user_id=user.id,
            recipe_id=recipe.id
        )
        print(result_1)

        print("\n--- Test 2: Immediate second view ---")
        result_2 = service.track_view(
            user_id=user.id,
            recipe_id=recipe.id
        )
        print(result_2)

        print("\n--- Test 3: Force last_viewed_at back 31 minutes ---")
        interaction = (
            db.query(Interaction)
            .filter(
                Interaction.user_id == user.id,
                Interaction.recipe_id == recipe.id
            )
            .first()
        )

        if not interaction:
            print("Interaction not found after first test.")
            return

        interaction.last_viewed_at = (
            datetime.now(timezone.utc)
            - timedelta(minutes=31)
        )

        db.commit()

        result_3 = service.track_view(
            user_id=user.id,
            recipe_id=recipe.id
        )
        print(result_3)

        print("\nFinal interaction row:")
        final_interaction = (
            db.query(Interaction)
            .filter(
                Interaction.user_id == user.id,
                Interaction.recipe_id == recipe.id
            )
            .first()
        )

        print("view_count:", final_interaction.view_count)
        print("first_viewed_at:", final_interaction.first_viewed_at)
        print("last_viewed_at:", final_interaction.last_viewed_at)

    finally:
        db.close()


if __name__ == "__main__":
    main()