import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.health import router as health_router
from app.core.config import get_settings
from app.core.errors import validation_error_handler

logger = logging.getLogger("mtg_judge_ai")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level)
    logger.info("Starting MTG-Judge-AI in %s", settings.app_env)
    yield
    logger.info("Stopping MTG-Judge-AI")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="MTG-Judge-AI",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )
    app.add_exception_handler(RequestValidationError, validation_error_handler)

    @app.middleware("http")
    async def add_request_id(request: Request, call_next):
        request.state.request_id = f"req-{id(request)}"
        return await call_next(request)

    app.include_router(health_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
