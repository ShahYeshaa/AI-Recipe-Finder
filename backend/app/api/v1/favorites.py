from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_db, get_current_user
from sqlalchemy.orm import Session

from app.services.favorite_service import FavoriteService
from app.models.user import User

router = APIRouter(prefix="/favorites", tags=["Favorites"])


@router.post("/{slug}")
def toggle_favorite(
    slug: str,
    current_user:User=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not current_user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        return FavoriteService(db).toggle_favorite(current_user, slug)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/")
def get_favorites(
    current_user:User=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return FavoriteService(db).get_favorites(current_user)

# =========================
# ADMIN ONLY ENDPOINTS
# =========================
def admin_required(user: User):
    if not user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )


@router.post("/admin/{user_id}/{slug}")
def admin_add_favorite(
    user_id: str,
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    admin_required(current_user)

    service = FavoriteService(db)

    user = service.db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return service.toggle_favorite(user, slug)


# @router.delete("/admin/{user_id}/{slug}")
# def admin_remove_favorite(
#     user_id: str,
#     slug: str,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):

#     admin_required(current_user)

#     service = FavoriteService(db)

#     user = service.db.query(User).filter(User.id == user_id).first()

#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")

#     # force remove only (no toggle)
#     result = service.repo.get(user.id, slug)

#     if not result:
#         raise HTTPException(
#             status_code=404,
#             detail="Recipe not in favorites"
#         )

#     service.repo.delete(result)

#     return {
#         "message": "Favorite removed by admin"
#     }


@router.delete("/admin/{user_id}/{slug}")
def admin_remove_favorite(
    user_id: str,
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    admin_required(current_user)

    service = FavoriteService(db)

    user = service.db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # ✅ FIX: use service method (NOT repo directly)
    return service.admin_remove_favorite(user, slug)

@router.get("/admin/{user_id}")
def admin_get_user_favorites(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    admin_required(current_user)

    service = FavoriteService(db)

    user = service.db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return service.get_favorites(user)