import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Float,
    DateTime,
    Text,
    JSON,
    Integer,
    Boolean
)

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.base import Base
from sqlalchemy.orm import relationship

class Recipe(Base):
    __tablename__ = "recipes"

    # 🧬 Primary Key (UUID)
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # 🔍 searchable fields
    recipe_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )

    slug: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    cuisine: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    meal_type: Mapped[str | None] = mapped_column(
    String(50),
    nullable=True,
    index=True
)

    difficulty: Mapped[str | None] = mapped_column(
        String(50),
        index=True
    )

    # ⏱ timing fields
    prep_time: Mapped[int] = mapped_column(Integer,default=0,nullable=False)
    cook_time: Mapped[int] = mapped_column(Integer,default=0,nullable=False)
    total_time: Mapped[int] = mapped_column(Integer,default=0,nullable=False)

    # 📦 core content
    servings: Mapped[int | None] = mapped_column(Integer)
    ingredients: Mapped[list] = mapped_column(JSON)
    directions: Mapped[list] = mapped_column(JSON)

    # ⭐ metadata
    rating: Mapped[float | None] = mapped_column(Float)
    url: Mapped[str | None] = mapped_column(Text)

    cuisine_confidence: Mapped[float | None] = mapped_column(Float,nullable=True)
    cuisine_path: Mapped[str | None] = mapped_column(Text)

    nutrition: Mapped[dict | None] = mapped_column(JSON)

    # 🤖 AI-generated fields
    summary: Mapped[str | None] = mapped_column(Text,nullable=True)

    # 🧠 vector reference (optional for now)
    embedding_id: Mapped[str | None] = mapped_column(
        String(255),
        index=True,
        nullable=True
    )

    normalized_ingredients: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True
    )

    search_tags: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True
    )

    # 🕒 timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    favorites = relationship(
        "Favorite",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )

    is_vegetarian = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )

    is_vegan = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )

    contains_meat = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )

    contains_seafood = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )

    contains_dairy = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )

    contains_egg = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )