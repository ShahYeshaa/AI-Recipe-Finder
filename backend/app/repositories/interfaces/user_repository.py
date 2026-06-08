# from sqlalchemy.orm import Session

# from app.models.user import User


# class UserRepository:

#     def __init__(self, db: Session):
#         self.db = db

#     def get_by_email(
#         self,
#         email: str
#     ):
#         return (
#             self.db.query(User)
#             .filter(User.email == email)
#             .first()
#         )

#     def get_by_id(
#         self,
#         user_id: str
#     ):
#         return (
#             self.db.query(User)
#             .filter(User.id == user_id)
#             .first()
#         )

#     def create(
#         self,
#         user: User
#     ):
#         self.db.add(user)
#         self.db.commit()
#         self.db.refresh(user)

#         return user

from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    def __init__(
        self,
        db: Session
    ):
        self.db = db

    def get_by_email(
        self,
        email: str
    ):
        return (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )

    def get_by_username(
        self,
        username: str
    ):
        return (
            self.db.query(User)
            .filter(User.username == username)
            .first()
        )

    def get_by_id(
        self,
        user_id: str
    ):
        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    def create(
        self,
        user: User
    ):
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def update_username(
        self,
        user: User,
        username: str
    ):

        user.username = username

        self.db.commit()
        self.db.refresh(user)

        return user