from __future__ import annotations

from datetime import datetime, timedelta, timezone

import httpx
from jose import JWTError, jwt

from app.core.config import Settings


class TokenValidator:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._jwks: dict | None = None
        self._jwks_expires_at: datetime = datetime.min.replace(tzinfo=timezone.utc)

    def _jwks_is_expired(self) -> bool:
        return datetime.now(tz=timezone.utc) >= self._jwks_expires_at

    def _fetch_jwks(self) -> dict:
        response = httpx.get(self._settings.keycloak_jwks_url, timeout=10.0)
        response.raise_for_status()
        payload = response.json()
        if "keys" not in payload:
            raise JWTError("JWKS payload does not contain keys")
        self._jwks = payload
        self._jwks_expires_at = datetime.now(tz=timezone.utc) + timedelta(minutes=5)
        return payload

    def _get_jwks(self) -> dict:
        if self._jwks is None or self._jwks_is_expired():
            return self._fetch_jwks()
        return self._jwks

    def decode_and_validate(self, token: str) -> dict:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        if not kid:
            raise JWTError("Token header does not include kid")

        keys = self._get_jwks().get("keys", [])
        key = next((candidate for candidate in keys if candidate.get("kid") == kid), None)
        if key is None:
            raise JWTError(f"Unable to find JWK for kid={kid}")

        algorithms = [item.strip() for item in self._settings.keycloak_algorithms.split(",") if item.strip()]

        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=self._settings.keycloak_audience,
            issuer=self._settings.keycloak_issuer,
        )
