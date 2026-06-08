# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session

# from app.database.session import SessionLocal
# from app.models.user import User
# from app.api.deps import get_current_user

# router = APIRouter(prefix="/users", tags=["Users"])


# def get_db():   
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# @router.get("/{user_id}")
# def get_user(
#     user_id: str,
#     current_user=Depends(
#         get_current_user
#     ),
#     db: Session = Depends(
#         get_db
#     )
# ):

#     user = db.query(User).filter(User.id == user_id).first()

#     if not user:
#         return {"error": "User not found"}

#     return {
#         "id": str(user.id),
#         "email": user.email,
#         "username": user.username,
#         "is_admin": user.is_admin
#     }


# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException
# )

# from sqlalchemy.orm import Session

# from app.api.deps import (
#     get_db,
#     get_current_user
# )

# from app.models.user import User


# router = APIRouter(
#     prefix="/users",
#     tags=["Users"]
# )


# @router.get("/{user_id}")
# def get_user(
#     user_id: str,
#     current_user=Depends(
#         get_current_user
#     ),
#     db: Session = Depends(
#         get_db
#     )
# ):

#     user = (
#         db.query(User)
#         .filter(User.id == user_id)
#         .first()
#     )

#     if not user:

#         raise HTTPException(
#             status_code=404,
#             detail="User not found"
#         )

#     return {
#         "id": str(user.id),
#         "email": user.email,
#         "username": user.username,
#         "is_admin": user.is_admin
#     }


# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException
# )

# from uuid import UUID
# from sqlalchemy.orm import Session

# from app.api.deps import (
#     get_db,
#     get_current_user
# )

# from app.models.user import User

# from app.schemas.auth import (
#     UpdateUsernameRequest
# )


# router = APIRouter(
#     prefix="/users",
#     tags=["Users"]
# )


# @router.get("/me")
# def get_me(
#     current_user=Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):

#     user = (
#         db.query(User)
#         .filter(
#             User.id == current_user["sub"]
#         )
#         .first()
#     )

#     if not user:
#         raise HTTPException(
#             status_code=404,
#             detail="User not found"
#         )

#     return {
#         "id": str(user.id),
#         "email": user.email,
#         "username": user.username,
#         "is_admin": user.is_admin
#     }


# @router.get("/{user_id}")
# def get_user(
#     user_id: str,
#     current_user=Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):

#     try:
#         UUID(user_id)

#     except ValueError:

#         raise HTTPException(
#             status_code=400,
#             detail="Invalid user id"
#         )

#     requester = (
#         db.query(User)
#         .filter(
#             User.id == current_user["sub"]
#         )
#         .first()
#     )

#     if not requester:

#         raise HTTPException(
#             status_code=404,
#             detail="User not found"
#         )

#     if not requester.is_admin:

#         raise HTTPException(
#             status_code=403,
#             detail="Only admin can access other users"
#         )

#     user = (
#         db.query(User)
#         .filter(
#             User.id == user_id
#         )
#         .first()
#     )

#     if not user:

#         raise HTTPException(
#             status_code=404,
#             detail="User not found"
#         )

#     return {
#         "id": str(user.id),
#         "email": user.email,
#         "username": user.username,
#         "is_admin": user.is_admin
#     }

# @router.put("/username")
# def update_username(
#     payload: UpdateUsernameRequest,
#     current_user: User = Depends(
#         get_current_user
#     ),
#     db: Session = Depends(
#         get_db
#     )
# ):

#     existing = (
#         db.query(User)
#         .filter(
#             User.username == payload.username
#         )
#         .first()
#     )

#     if existing:
#         raise HTTPException(
#             status_code=400,
#             detail="Username already exists"
#         )

#     current_user.username = payload.username

#     db.commit()
#     db.refresh(current_user)

#     return {
#         "message": "Username updated",
#         "username": current_user.username
#     }

from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.api.deps import (
    get_db,
    get_current_user
)

from app.models.user import User
from app.schemas.auth import UpdateUsernameRequest


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me")
def get_me(
    current_user: User = Depends(
        get_current_user
    )
):

    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "username": current_user.username,
        "is_admin": current_user.is_admin
    }


@router.get("/{user_id}")
def get_user(
    user_id: str,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_db
    )
):

    try:
        UUID(user_id)

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid user id"
        )

    user = (
        db.query(User)
        .filter(
            User.id == user_id
        )
        .first()
    )

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not current_user.is_admin and str(current_user.id) != user_id:

        raise HTTPException(
            status_code=403,
            detail="Only admin can access other users"
        )

    return {
        "id": str(user.id),
        "email": user.email,
        "username": user.username,
        "is_admin": user.is_admin
    }

@router.put("/username")
def update_username(
    payload: UpdateUsernameRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_db
    )
):

    existing = (
        db.query(User)
        .filter(
            User.username == payload.username
        )
        .first()
    )

    if existing and existing.id != current_user.id:

        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    current_user.username = payload.username

    db.commit()

    db.refresh(current_user)

    return {
        "message": "Username updated successfully",
        "username": current_user.username
    }