from sqlalchemy.orm import Session

from app.models.interaction import Interaction


class PostgresInteractionRepository:

    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: str, recipe_id: str):
        return (
            self.db.query(Interaction)
            .filter(
                Interaction.user_id == user_id,
                Interaction.recipe_id == recipe_id
            )
            .first()
        )

    def add(self, interaction: Interaction):
        self.db.add(interaction)
        self.db.commit()
        self.db.refresh(interaction)
        return interaction

    def update(self, interaction: Interaction):
        self.db.commit()
        self.db.refresh(interaction)
        return interaction