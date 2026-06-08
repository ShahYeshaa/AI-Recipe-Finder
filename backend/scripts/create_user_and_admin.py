from app.database.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash


def create_users():

    db = SessionLocal()

    try:
        # prevent duplicates
        existing_admin = db.query(User).filter(User.email == "admin@example.com").first()
        existing_user = db.query(User).filter(User.email == "user@example.com").first()

        if not existing_admin:
            admin = User(
                email="admin@example.com",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                is_admin=True
            )
            db.add(admin)

        if not existing_user:
            user = User(
                email="user@example.com",
                username="user",
                hashed_password=get_password_hash("user123"),
                is_admin=False
            )
            db.add(user)

        db.commit()
        print("Admin and User ensured successfully")

    except Exception as e:
        db.rollback()
        print(f"Error: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    create_users()