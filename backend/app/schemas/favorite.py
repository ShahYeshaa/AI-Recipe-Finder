# from pydantic import BaseModel


# class FavoriteSlugRequest(BaseModel):
#     slug: str


# class FavoriteUserRequest(BaseModel):
#     user_id: str
#     slug: str

from pydantic import BaseModel
from typing import Optional


class FavoriteResponse(BaseModel):
    recipe_id: str
    recipe_name: str
    slug: str
    cuisine: Optional[str] = None