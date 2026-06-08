# from fastapi import FastAPI

# from app.core.config import settings
# # from app.database.init_db import init_db

# # routers
# from app.api.v1.auth import router as auth_router
# from app.api.v1.users import router as users_router
# from app.api.v1.recipes import router as recipes_router
# # from app.api.v1.favorites import router as favorites_router
# # from app.api.v1.recommendations import router as recommendations_router
# # from app.api.v1.analytics import router as analytics_router
# from app.api.v1.health import router as health_router


# app = FastAPI(
#     title=settings.APP_NAME
# )


# # -------------------------
# # Startup event
# # -------------------------
# # @app.on_event("startup")
# # def startup():
# #     init_db()


# # -------------------------
# # API version prefix
# # -------------------------
# API_PREFIX = "/api/v1"


# # -------------------------
# # Routers
# # -------------------------
# app.include_router(health_router, prefix=API_PREFIX, tags=["Health"])

# app.include_router(auth_router, prefix=API_PREFIX, tags=["Auth"])

# app.include_router(users_router, prefix=API_PREFIX, tags=["Users"])

# app.include_router(recipes_router, prefix=API_PREFIX, tags=["Recipes"])




from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import Request

from fastapi.responses import JSONResponse

from app.core.config import settings

from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.recipes import router as recipes_router
from app.api.v1.health import router as health_router
from app.api.v1.favorites import router as favorites_router
from app.core.exceptions import AppException
from app.api.v1.search import router as search_router
from app.api.v1.recommendations import router as recommendation_router

app = FastAPI(
    title=settings.APP_NAME
)


@app.exception_handler(
    HTTPException
)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail
        }
    )


@app.exception_handler(
    Exception
)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error"
        }
    )


API_PREFIX = "/api/v1"

app.include_router(
    health_router,
    prefix=API_PREFIX
)

app.include_router(
    auth_router,
    prefix=API_PREFIX
)

app.include_router(
    users_router,
    prefix=API_PREFIX
)

app.include_router(
    recipes_router,
    prefix=API_PREFIX
)

app.include_router(
    favorites_router,
    prefix=API_PREFIX
)

app.include_router(
    search_router, 
    prefix=API_PREFIX
)

app.include_router(
    recommendation_router, 
    prefix=API_PREFIX
)