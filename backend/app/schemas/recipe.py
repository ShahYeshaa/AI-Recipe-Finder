from pydantic import BaseModel


class RecipeResponse(BaseModel):
    id: str
    title: str
    cuisine: str | None = None
    difficulty: str | None

    model_config = {
        "from_attributes": True
    }