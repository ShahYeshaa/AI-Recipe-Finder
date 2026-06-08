# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session

# from app.database.session import SessionLocal
# from app.models.user import User
# from app.core.security import get_password_hash, verify_password

# router = APIRouter(prefix="/auth", tags=["Auth"])


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# @router.post("/register")
# def register(email: str, username: str, password: str, db: Session = Depends(get_db)):

#     existing = db.query(User).filter(User.email == email).first()
#     if existing:
#         raise HTTPException(status_code=400, detail="User already exists")

#     user = User(
#         email=email,
#         username=username,
#         hashed_password=get_password_hash(password),
#         is_admin=False
#     )

#     db.add(user)
#     db.commit()

#     return {"message": "User created successfully"}


# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException
# )

# from sqlalchemy.orm import Session

# from app.api.deps import get_db

# from app.schemas.auth import (
#     RegisterRequest,
#     LoginRequest
# )

# from app.services.auth_service import (
#     AuthService
# )

# router = APIRouter(
#     prefix="/auth",
#     tags=["Auth"]
# )


# @router.post("/register")
# def register(
#     payload: RegisterRequest,
#     db: Session = Depends(get_db)
# ):

#     service = AuthService(db)

#     try:

#         user = service.register(
#             payload.email,
#             payload.username,
#             payload.password
#         )

#         return {
#             "id": str(user["user"].id),
#             "email": user["user"].email,
#             "access_token": user["access_token"],
#             "refresh_token": user["refresh_token"]
#         }

#     except ValueError as e:

#         raise HTTPException(
#             status_code=400,
#             detail=str(e)
#         )


# @router.post("/login")
# def login(
#     payload: LoginRequest,
#     db: Session = Depends(get_db)
# ):

#     service = AuthService(db)

#     try:

#         return service.login(
#             payload.email,
#             payload.password
#         )

#     except ValueError as e:

#         raise HTTPException(
#             status_code=401,
#             detail=str(e)
#         )


# @router.post("/logout")
# def logout():
#     return {
#         "message": "Logout successful"
#     }

# @router.post("/refresh")
# def refresh_token(
#     payload: RefreshRequest
# ):

#     decoded = decode_access_token(
#         payload.refresh_token
#     )

#     if decoded is None:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid refresh token"
#         )

#     if decoded.get("type") != "refresh":
#         raise HTTPException(
#             status_code=401,
#             detail="Not a refresh token"
#         )

#     access_token = create_access_token(
#         decoded["sub"]
#     )

#     return {
#         "access_token": access_token
#     }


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

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RefreshRequest
)

from app.services.auth_service import (
    AuthService
)

from app.core.security import (
    decode_token,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


@router.post("/register")
def register(
    payload: RegisterRequest,
    db: Session = Depends(
        get_db
    )
):

    try:

        result = AuthService(
            db
        ).register(
            payload.email,
            payload.username,
            payload.password
        )

        return {
            "id":
                str(
                    result["user"].id
                ),

            "email":
                result["user"].email,

            "access_token":
                result["access_token"],

            "refresh_token":
                result["refresh_token"]
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/login")
def login(
    payload: LoginRequest,
    db: Session = Depends(
        get_db
    )
):

    try:

        return AuthService(
            db
        ).login(
            payload.email,
            payload.password
        )

    except ValueError as e:

        raise HTTPException(
            status_code=401,
            detail=str(e)
        )


@router.post("/refresh")
def refresh_token(
    payload: RefreshRequest
):

    decoded = decode_token(
        payload.refresh_token
    )

    if decoded is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    if decoded.get(
        "type"
    ) != "refresh":

        raise HTTPException(
            status_code=401,
            detail="Refresh token required"
        )

    return {
        "access_token":
            create_access_token(
                decoded["sub"]
            )
    }


@router.post("/logout")
def logout(
    current_user=Depends(
        get_current_user
    )
):

    return {
        "message": "Logout successful",
        "user_id": str(
            current_user.id
        )
    }