# from app.models.user import User

# from app.repositories.interfaces.user_repository import UserRepository

# from app.core.security import (
#     get_password_hash,
#     verify_password,
#     create_access_token
# )


# class AuthService:

#     def __init__(self, db):
#         self.repo = UserRepository(db)

#     def register(
#         self,
#         email: str,
#         username: str,
#         password: str
#     ):

#         existing = self.repo.get_by_email(email)

#         if existing:
#             raise ValueError(
#                 "Email already exists"
#             )

#         user = User(
#             email=email,
#             username=username,
#             hashed_password=get_password_hash(password)
#         )

#         access_token = create_access_token(
#             str(user.id)
#         )

#         refresh_token = create_refresh_token(
#             str(user.id)
#         )

#         return {
#             "user": user,
#             "access_token": access_token,
#             "refresh_token": refresh_token
#         }


#     def login(
#         self,
#         email: str,
#         password: str
#     ):

#         user = self.repo.get_by_email(email)

#         if not user:
#             raise ValueError(
#                 "Invalid credentials"
#             )

#         if not verify_password(
#             password,
#             user.hashed_password
#         ):
#             raise ValueError(
#                 "Invalid credentials"
#             )

#         token = create_access_token(
#             str(user.id)
#         )

#         return {
#             "access_token": token,
#             "token_type": "bearer",
#             "is_admin": user.is_admin
#         }

# from app.models.user import User

# from app.repositories.interfaces.user_repository import (
#     UserRepository
# )

# from app.core.security import (
#     get_password_hash,
#     verify_password,
#     create_access_token,
#     create_refresh_token
# )


# class AuthService:

#     def __init__(self, db):

#         self.repo = UserRepository(db)

#     def register(
#         self,
#         email: str,
#         username: str,
#         password: str
#     ):

#         existing = self.repo.get_by_email(
#             email
#         )

#         if existing:

#             raise ValueError(
#                 "Email already exists"
#             )

#         user = User(
#             email=email,
#             username=username,
#             hashed_password=get_password_hash(
#                 password
#             )
#         )

#         user = self.repo.create(user)

#         access_token = (
#             create_access_token(
#                 str(user.id)
#             )
#         )

#         refresh_token = (
#             create_refresh_token(
#                 str(user.id)
#             )
#         )

#         return {
#             "user": user,
#             "access_token": access_token,
#             "refresh_token": refresh_token
#         }

#     def login(
#         self,
#         email: str,
#         password: str
#     ):

#         user = self.repo.get_by_email(
#             email
#         )

#         if not user:

#             raise ValueError(
#                 "Invalid credentials"
#             )

#         if not verify_password(
#             password,
#             user.hashed_password
#         ):

#             raise ValueError(
#                 "Invalid credentials"
#             )

#         return {
#             "access_token":
#                 create_access_token(
#                     str(user.id)
#                 ),

#             "refresh_token":
#                 create_refresh_token(
#                     str(user.id)
#                 ),

#             "token_type":
#                 "bearer",

#             "is_admin":
#                 user.is_admin
#         }

from app.models.user import User

from app.repositories.interfaces.user_repository import (
    UserRepository
)

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token
)


class AuthService:

    def __init__(
        self,
        db
    ):
        self.repo = UserRepository(db)

    def register(
        self,
        email: str,
        username: str,
        password: str
    ):

        if self.repo.get_by_email(email):
            raise ValueError(
                "Email already exists"
            )

        if self.repo.get_by_username(username):
            raise ValueError(
                "Username already exists"
            )

        user = User(
            email=email,
            username=username,
            hashed_password=get_password_hash(
                password
            )
        )

        user = self.repo.create(user)

        return {
            "user": user,
            "access_token": create_access_token(
                str(user.id)
            ),
            "refresh_token": create_refresh_token(
                str(user.id)
            )
        }

    def login(
        self,
        email: str,
        password: str
    ):

        user = self.repo.get_by_email(
            email
        )

        if not user:
            raise ValueError(
                "User not found"
            )

        if not verify_password(
            password,
            user.hashed_password
        ):
            raise ValueError(
                "Invalid password"
            )

        return {
            "user_id": str(user.id),
            "username": user.username,
            "is_admin": user.is_admin,
            "access_token": create_access_token(
                str(user.id)
            ),
            "refresh_token": create_refresh_token(
                str(user.id)
            ),
            "token_type": "bearer"
        }