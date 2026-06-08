# from passlib.context import CryptContext

# # Argon2 is modern, secure, and recommended
# pwd_context = CryptContext(
#     schemes=["argon2"],
#     deprecated="auto"
# )


# def get_password_hash(password: str) -> str:
#     """
#     Hash plain password using Argon2.
#     """

#     if not isinstance(password, str):
#         password = str(password)

#     password = password.strip()

#     return pwd_context.hash(password)


# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """
#     Verify plain password against stored hash.
#     """

#     return pwd_context.verify(plain_password, hashed_password)


# from datetime import datetime, timedelta, timezone

# from jose import jwt, JWTError
# from passlib.context import CryptContext

# from app.core.config import settings


# pwd_context = CryptContext(
#     schemes=["argon2"],
#     deprecated="auto"
# )


# def get_password_hash(password: str) -> str:
#     return pwd_context.hash(password)


# def verify_password(password: str, hashed_password: str) -> bool:
#     return pwd_context.verify(password, hashed_password)


# def create_access_token(
#     user_id: str,
#     expires_minutes: int = 60
# ):
#     expire = datetime.now(timezone.utc) + timedelta(
#         minutes=expires_minutes
#     )

#     payload = {
#         "sub": user_id,
#         "type": "access",
#         "exp": expire
#     }

#     return jwt.encode(
#         payload,
#         settings.JWT_SECRET_KEY,
#         algorithm=settings.ALGORITHM
#     )


# def decode_access_token(token: str):

#     try:
#         payload = jwt.decode(
#             token,
#             settings.JWT_SECRET_KEY,
#             algorithms=[settings.JWT_ALGORITHM]
#         )

#         return payload

#     except JWTError:
#         return None
    
# def create_refresh_token(
#     user_id: str,
#     expires_days: int = 7
# ):
#     expire = datetime.now(timezone.utc) + timedelta(
#         days=expires_days
#     )

#     payload = {
#         "sub": user_id,
#         "type": "refresh",
#         "exp": expire
#     }

#     return jwt.encode(
#         payload,
#         settings.JWT_SECRET_KEY,
#         algorithm=settings.ALGORITHM
#     )

from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings


pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    password: str,
    hashed_password: str
) -> bool:
    return pwd_context.verify(
        password,
        hashed_password
    )


def create_access_token(
    user_id: str
) -> str:

    expire = (
        datetime.now(timezone.utc)
        + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    )

    payload = {
        "sub": user_id,
        "type": "access",
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def create_refresh_token(
    user_id: str
) -> str:

    expire = (
        datetime.now(timezone.utc)
        + timedelta(days=7)
    )

    payload = {
        "sub": user_id,
        "type": "refresh",
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def decode_token(
    token: str
):

    try:

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        return payload

    except JWTError:

        return None