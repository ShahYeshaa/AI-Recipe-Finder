from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Query,
    HTTPException
)

from sqlalchemy.orm import Session

from app.api.deps import (
    get_db,
    get_current_user,
    get_admin_user
)

# from app.models.recipe import Recipe
from app.services.recipe_service import RecipeService
from app.models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import decode_token
from app.services.search_log_service import SearchLogService
from app.services.preference_service import PreferenceService
from app.services.interaction_service import InteractionService

router = APIRouter(
    prefix="/recipes",
    tags=["Recipes"]
)
optional_security = HTTPBearer(auto_error=False)

def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(optional_security),
    db: Session = Depends(get_db)
):
    if credentials is None:
        return None

    payload = decode_token(credentials.credentials)

    if payload is None:
        return None

    if payload.get("type") != "access":
        return None

    return (
        db.query(User)
        .filter(User.id == payload["sub"])
        .first()
    )

@router.get("/")
def list_recipes(
    page: int = Query(
        1,
        ge=1
    ),
    limit: int = Query(
        20,
        ge=1,
        le=100
    ),
    db: Session = Depends(
        get_db
    )
):

#     offset = (
#         page - 1
#     ) * limit

#     recipes = (
#         db.query(Recipe)
#         .offset(offset)
#         .limit(limit)
#         .all()
#     )

#     return recipes
    service = RecipeService(db)

    return service.list_recipes(
        page=page,
        limit=limit
    )


# @router.get("/search")
# def search_recipes(
#     q: str,
#     db: Session = Depends(
#         get_db
#     )
# ):

#     recipes = (
#         db.query(Recipe)
#         .filter(
#             Recipe.recipe_name.ilike(
#                 f"%{q}%"
#             )
#         )
#         .limit(20)
#         .all()
#     )

#     return recipes


@router.get("/search")
def search_recipes(
    q: str,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db)
):

    # user_id = current_user.id if current_user else None

    # SearchLogService(db).log_search(
    #     query=q,
    #     user_id=user_id
    # )

    # if current_user:
    #     PreferenceService(db).update_from_search_query(
    #         user_id=current_user.id,
    #         query=q
    #     )

    # recipes = (
    #     db.query(Recipe)
    #     .filter(
    #         Recipe.recipe_name.ilike(
    #             f"%{q}%"
    #         )
    #     )
    #     .limit(20)
    #     .all()
    # )

    # return recipes
    service = RecipeService(db)

    return service.search_recipes(
        query=q,
        current_user=current_user
    )


# @router.get("/slug/{slug}")
# def get_recipe_by_slug(
#     slug: str,
#     admin: User = Depends(
#         get_admin_user
#     ),
#     db: Session = Depends(
#         get_db
#     )
# ):

#     recipe = (
#         db.query(Recipe)
#         .filter(
#             Recipe.slug == slug
#         )
#         .first()
#     )

#     if not recipe:

#         raise HTTPException(
#             status_code=404,
#             detail="Recipe not found"
#         )

#     return recipe


# @router.get("/slug/{slug}")
# def get_recipe_by_slug(
#     slug: str,
#     current_user: User | None = Depends(get_optional_user),
#     db: Session = Depends(get_db)
# ):

#     recipe = (
#         db.query(Recipe)
#         .filter(Recipe.slug == slug)
#         .first()
#     )

#     if not recipe:
#         raise HTTPException(
#             status_code=404,
#             detail="Recipe not found"
#         )

#     if current_user:
#         track_result = InteractionService(db).track_view(
#             user_id=current_user.id,
#             recipe_id=recipe.id
#         )

#         if track_result.get("tracked"):
#             PreferenceService(db).update_from_recipe_view(
#                 user_id=current_user.id,
#                 recipe=recipe
#             )

#     return recipe

# @router.get("/slug/{slug}")
# def get_recipe_by_slug(
#     slug: str,
#     credentials: HTTPAuthorizationCredentials | None = Depends(optional_security),
#     db: Session = Depends(get_db)
# ):

    # recipe = (
    #     db.query(Recipe)
    #     .filter(Recipe.slug == slug)
    #     .first()
    # )

    # if not recipe:
    #     raise HTTPException(
    #         status_code=404,
    #         detail="Recipe not found"
    #     )

    # current_user = None

    # if credentials is not None:
    #     payload = decode_token(credentials.credentials)

    #     if payload and payload.get("type") == "access":
    #         current_user = (
    #             db.query(User)
    #             .filter(User.id == payload["sub"])
    #             .first()
    #         )

    # if current_user:
    #     track_result = InteractionService(db).track_view(
    #         user_id=current_user.id,
    #         recipe_id=recipe.id
    #     )

    #     if track_result.get("tracked"):
    #         PreferenceService(db).update_from_recipe_view(
    #             user_id=current_user.id,
    #             recipe=recipe
    #         )

    # return recipe
@router.get("/slug/{slug}")
def get_recipe_by_slug(
    slug: str,
    current_user: User | None = Depends(
        get_optional_user
    ),
    db: Session = Depends(get_db)
):
    print("SLUG ENDPOINT HIT:", slug)
    service = RecipeService(db)

    return service.get_recipe_by_slug(
        slug=slug,
        current_user=current_user
    )


@router.get("/{recipe_id}")
def get_recipe(
    recipe_id: str,
    admin: User = Depends(
        get_admin_user
    ),
    db: Session = Depends(
        get_db
    )
):

    # try:
    #     UUID(recipe_id)

    # except ValueError:

    #     raise HTTPException(
    #         status_code=400,
    #         detail="Invalid recipe id"
    #     )

    # recipe = (
    #     db.query(Recipe)
    #     .filter(
    #         Recipe.id == recipe_id
    #     )
    #     .first()
    # )

    # if not recipe:

    #     raise HTTPException(
    #         status_code=404,
    #         detail="Recipe not found"
    #     )

    # return recipe

    service = RecipeService(db)

    return service.get_recipe_by_id(
        recipe_id=recipe_id
    )