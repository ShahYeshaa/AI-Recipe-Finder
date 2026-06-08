from datetime import datetime, timezone, timedelta

from app.models.interaction import Interaction
from app.repositories.implementations.postgres_interaction_repository import (
    PostgresInteractionRepository
)


class InteractionService:

    VIEW_COOLDOWN_MINUTES = 30

    def __init__(self, db):
        self.db = db
        self.repo = PostgresInteractionRepository(db)

    def track_view(self, user_id: str, recipe_id: str):

        now = datetime.now(timezone.utc)

        interaction = self.repo.get(
            user_id=user_id,
            recipe_id=recipe_id
        )

        if not interaction:
            interaction = Interaction(
                user_id=user_id,
                recipe_id=recipe_id,
                view_count=1,
                first_viewed_at=now,
                last_viewed_at=now
            )

            self.repo.add(interaction)

            return {
                "tracked": True,
                "action": "created",
                "view_count": interaction.view_count
            }

        last_viewed_at = interaction.last_viewed_at

        if last_viewed_at.tzinfo is None:
            last_viewed_at = last_viewed_at.replace(
                tzinfo=timezone.utc
            )

        cooldown_until = last_viewed_at + timedelta(
            minutes=self.VIEW_COOLDOWN_MINUTES
        )

        if now < cooldown_until:
            return {
                "tracked": False,
                "action": "cooldown",
                "view_count": interaction.view_count
            }

        interaction.view_count += 1
        interaction.last_viewed_at = now

        self.repo.update(interaction)

        return {
            "tracked": True,
            "action": "updated",
            "view_count": interaction.view_count
        }