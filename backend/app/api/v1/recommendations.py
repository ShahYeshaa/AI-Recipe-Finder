# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session

# from app.database.session import SessionLocal
# from app.models.recipe import Recipe

# router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# @router.get("/{user_id}")
# def get_recommendations(user_id: str, db: Session = Depends(get_db)):

#     # TEMP: simple fallback logic
#     recipes = db.query(Recipe).limit(10).all()

#     return [
#         {
#             "id": r.id,
#             "name": r.recipe_name,
#             "cuisine": r.cuisine
#         }
#         for r in recipes
#     ]

# from fastapi import APIRouter, Depends, Query
# from sqlalchemy.orm import Session

# from app.api.deps import get_db, get_current_user
# from app.models.user import User
# from app.services.recommendation_service import RecommendationService


# router = APIRouter(
#     prefix="/recommendations",
#     tags=["Recommendations"]
# )


# @router.get("/personalized")
# def get_personalized_recommendations(
#     limit: int = Query(10, ge=1, le=50),
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     service = RecommendationService(db)

#     return service.get_personalized_recommendations(
#         user_id=current_user.id,
#         limit=limit
#     )


# @router.get("/similar/{slug}")
# def get_similar_recipes(
#     slug: str,
#     limit: int = Query(10, ge=1, le=50),
#     db: Session = Depends(get_db)
# ):
#     service = RecommendationService(db)

#     return service.get_similar_recipes(
#         recipe_slug=slug,
#         limit=limit
#     )

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.services.recommendation_service import RecommendationService


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


@router.get("/personalized")
def get_personalized_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = RecommendationService(db)

    return service.get_personalized_recommendations(
        user_id=current_user.id,
        limit=limit
    )


@router.get("/similar/{slug}")
def get_similar_recipes(
    slug: str,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    service = RecommendationService(db)

    return service.get_similar_recipes(
        recipe_slug=slug,
        limit=limit
    )


@router.get("/trending")
def get_trending_recipes(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    service = RecommendationService(db)

    return service.get_trending_recipes(
        limit=limit
    )