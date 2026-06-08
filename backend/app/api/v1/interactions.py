from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.interaction import Interaction

router = APIRouter(prefix="/interactions", tags=["Interactions"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/log")
def log_interaction(
    user_id: str,
    recipe_id: int,
    action: str,
    db: Session = Depends(get_db)
):

    interaction = Interaction(
        user_id=user_id,
        recipe_id=recipe_id,
        action=action
    )

    db.add(interaction)
    db.commit()

    return {"message": "Interaction logged"}