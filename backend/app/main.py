"""FastAPI application factory and ASGI entrypoint."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestIdMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.repositories.factory import init_repository_container
from app.services.elevenlabs_client import ElevenLabsClient
from app.services.twilio_service import TwilioService
from app.tools.registry import build_default_registry

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging()
    logger.info("starting_app", extra={"environment": settings.ENVIRONMENT})

    await init_repository_container()
    app.state.elevenlabs_client = ElevenLabsClient(settings)
    app.state.twilio_service = TwilioService(settings)
    app.state.tool_registry = build_default_registry()

    yield

    await app.state.elevenlabs_client.aclose()
    await app.state.twilio_service.aclose()
    logger.info("shutting_down_app")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(
        RateLimitMiddleware,
        requests_per_minute=settings.RATE_LIMIT_PER_MINUTE,
        webhook_requests_per_minute=settings.WEBHOOK_RATE_LIMIT_PER_MINUTE,
        webhook_path_prefix=f"{settings.API_V1_PREFIX}/webhooks",
    )
    app.add_middleware(RequestIdMiddleware)

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health", tags=["health"])
    async def health() -> dict:
        return {"status": "ok", "environment": settings.ENVIRONMENT}

    return app


app = create_app()
