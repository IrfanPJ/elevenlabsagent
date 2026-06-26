from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import (
    analytics,
    appointments,
    auth,
    calls,
    conversations,
    faq,
    leads,
    webhooks_elevenlabs,
    webhooks_twilio,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(calls.router)
api_router.include_router(conversations.router)
api_router.include_router(leads.router)
api_router.include_router(appointments.router)
api_router.include_router(faq.router)
api_router.include_router(analytics.router)
api_router.include_router(webhooks_elevenlabs.router)
api_router.include_router(webhooks_twilio.router)
