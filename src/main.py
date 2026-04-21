import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from src.config import settings
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="PetPulse",
        description="API for task-based pet sitting platform",
        version="1.0.0",
        docs_url="/docs",
        lifespan=lifespan,
    )

    app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET_KEY)  # type: ignore[arg-type]
    app.add_middleware(
        CORSMiddleware,  # type: ignore[arg-type]
        allow_origins=[settings.FRONTEND_URL],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from src.domains.auth.router import router as auth_router
    from src.domains.admin.router import router as admin_router
    from src.domains.bookings.router import router as bookings_router
    from src.domains.notifications.router import router as notifications_router
    from src.domains.pets.router import router as pets_router
    from src.domains.services.router import router as services_router
    from src.domains.tasks.router import router as tasks_router
    from src.domains.users.router import router as users_router
    from src.domains.reviews.router import router as reviews_router

    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(admin_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    app.include_router(pets_router, prefix="/api/v1")
    app.include_router(services_router, prefix="/api/v1")
    app.include_router(bookings_router, prefix="/api/v1")
    app.include_router(notifications_router, prefix="/api/v1")
    app.include_router(tasks_router, prefix="/api/v1")
    app.include_router(reviews_router, prefix="/api/v1")

    @app.get("/health")
    async def health_check() -> dict[str, str]:
        return {"message": "server is up"}

    return app


app = create_app()
