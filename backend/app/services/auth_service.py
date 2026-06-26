from __future__ import annotations

from app.core.config import Settings
from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, verify_password


class AuthService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def login(self, username: str, password: str) -> str:
        if username != self._settings.ADMIN_USERNAME or not verify_password(password, self._settings.ADMIN_PASSWORD_HASH):
            raise UnauthorizedError("Invalid username or password")
        return create_access_token(subject=username, settings=self._settings)
