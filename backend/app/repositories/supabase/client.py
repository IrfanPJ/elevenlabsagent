"""Async Supabase client factory.

Lazily imports `supabase` so the dependency is optional when running with the
default in-memory backend (`REPOSITORY_BACKEND=memory`).
"""
from __future__ import annotations

from app.core.config import Settings

_client_cache: dict[str, object] = {}


async def get_async_supabase_client(settings: Settings):
    """Return a cached async Supabase client built from app settings.

    Raises a clear error if Supabase support is requested but the optional
    `supabase` dependency isn't installed or env vars aren't configured.
    """
    if "client" in _client_cache:
        return _client_cache["client"]

    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
        raise RuntimeError(
            "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set to use the supabase repository backend."
        )

    try:
        from supabase import acreate_client
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "The 'supabase' package is required for REPOSITORY_BACKEND=supabase. "
            "Install it with `pip install supabase`."
        ) from exc

    client = await acreate_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    _client_cache["client"] = client
    return client
