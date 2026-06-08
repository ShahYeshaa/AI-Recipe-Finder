from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.v1.recipes import get_optional_user
from app.models.user import User
from app.services.search_service import SearchService
from fastapi import Query
from typing import Optional

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


class NaturalSearchRequest(BaseModel):
    query: str
    limit: int = 20


@router.post("/natural")
def natural_language_search(
    request: NaturalSearchRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db)
):

    service = SearchService(db)

    return service.search_from_query(
        query=request.query,
        current_user=current_user,
        limit=request.limit
    )

@router.get("/filters")
def filter_search(
    q: Optional[str] = None,
    cuisine: Optional[str] = None,
    meal_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    tags: list[str] = Query(default=[]),
    max_total_time: Optional[int] = None,
    is_vegetarian: Optional[bool] = None,
    is_vegan: Optional[bool] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    service = SearchService(db)

    return service.search_with_filters(
        q=q,
        cuisine=cuisine,
        meal_type=meal_type,
        difficulty=difficulty,
        tags=tags,
        max_total_time=max_total_time,
        is_vegetarian=is_vegetarian,
        is_vegan=is_vegan,
        page=page,
        limit=limit
    )