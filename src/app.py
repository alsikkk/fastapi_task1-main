import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from src.api.middleware.user_action_logger import UserActionLoggingMiddleware
from src.api.routers.auth import router as auth_router
from src.api.routers.category import router as category_router
from src.api.routers.comment import router as comment_router
from src.api.routers.location import router as location_router
from src.api.routers.post import router as post_router
from src.api.routers.users import router as users_router
from src.core.config import settings
from src.infrastructure.database import database

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.init_db()
    yield
    await database.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="FastAPI Blog",
        root_path=settings.ROOT_PATH,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ORIGINS.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(UserActionLoggingMiddleware)

    app.include_router(users_router, tags=["Users"])
    app.include_router(auth_router, prefix="/auth", tags=["Auth"])
    app.include_router(location_router, tags=["Locations"])
    app.include_router(category_router, tags=["Categories"])
    app.include_router(post_router, tags=["Posts"])
    app.include_router(comment_router, tags=["Comments"])

    return app
