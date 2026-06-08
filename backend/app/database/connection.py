from sqlalchemy import create_engine

from app.core.config import settings

print("Database url :",settings.DATABASE_URL)
engine = create_engine(
    settings.DATABASE_URL,
    echo=False
)