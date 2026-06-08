from app.database.connection import engine
from app.database.base import Base

from app.models.user import User
from app.models.recipe import Recipe
from app.models.favorite import Favorite
from app.models.interaction import Interaction
from app.models.search_log import SearchLog
from app.models.user_preference import UserPreference

def init_db():

    print("Database URL:")
    print(engine.url)

    print("\nDiscovered Tables:")
    print(Base.metadata.tables.keys())

    Base.metadata.create_all(bind=engine)

    print("\nTables created successfully")


if __name__ == "__main__":
    init_db()