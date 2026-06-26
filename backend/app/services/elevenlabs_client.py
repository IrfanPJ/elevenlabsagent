"""Thin async HTTP client around the ElevenLabs Conversational AI REST API."""
from __future__ import annotations

import logging

import httpx

from app.core.config import Settings
from app.core.exceptions import UpstreamServiceError

logger = logging.getLogger(__name__)


class ElevenLabsClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._http = httpx.AsyncClient(
            base_url=str(settings.ELEVENLABS_BASE_URL),
            headers={"xi-api-key": settings.ELEVENLABS_API_KEY},
            timeout=httpx.Timeout(15.0),
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    async def get_conversation(self, conversation_id: str) -> dict:
        """Fetch full conversation detail (transcript, analysis, metadata)."""
        try:
            response = await self._http.get(f"/v1/convai/conversations/{conversation_id}")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            logger.error("elevenlabs_get_conversation_failed", extra={"conversation_id": conversation_id, "error": str(exc)})
            raise UpstreamServiceError(f"Failed to fetch ElevenLabs conversation {conversation_id}") from exc

    async def list_conversations(self, *, agent_id: str | None = None, cursor: str | None = None) -> dict:
        params: dict[str, str] = {}
        if agent_id:
            params["agent_id"] = agent_id
        if cursor:
            params["cursor"] = cursor
        try:
            response = await self._http.get("/v1/convai/conversations", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            logger.error("elevenlabs_list_conversations_failed", extra={"error": str(exc)})
            raise UpstreamServiceError("Failed to list ElevenLabs conversations") from exc

    async def get_signed_url(self, agent_id: str) -> str:
        """Used when the backend needs to originate a conversation (e.g. outbound calls)."""
        try:
            response = await self._http.get(
                "/v1/convai/conversation/get-signed-url", params={"agent_id": agent_id}
            )
            response.raise_for_status()
            return response.json()["signed_url"]
        except httpx.HTTPError as exc:
            logger.error("elevenlabs_get_signed_url_failed", extra={"agent_id": agent_id, "error": str(exc)})
            raise UpstreamServiceError("Failed to get ElevenLabs signed URL") from exc
