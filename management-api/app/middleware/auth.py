from __future__ import annotations

from typing import Iterable

from fastapi import Request
from fastapi.responses import JSONResponse
from jose import JWTError
from starlette.middleware.base import BaseHTTPMiddleware

from app.auth.token_validator import TokenValidator


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        auth_enabled: bool,
        token_validator: TokenValidator,
        public_paths: Iterable[str] | None = None,
    ) -> None:
        super().__init__(app)
        self._auth_enabled = auth_enabled
        self._token_validator = token_validator
        self._public_paths = set(public_paths or [])

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if request.method == "OPTIONS" or not self._auth_enabled or path in self._public_paths:
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"error": {"code": "AUTH_REQUIRED", "message": "Missing Bearer token"}},
            )

        token = auth_header.removeprefix("Bearer ").strip()
        if not token:
            return JSONResponse(
                status_code=401,
                content={"error": {"code": "AUTH_REQUIRED", "message": "Missing Bearer token"}},
            )

        try:
            claims = self._token_validator.decode_and_validate(token)
        except JWTError as exc:
            return JSONResponse(
                status_code=401,
                content={"error": {"code": "INVALID_TOKEN", "message": str(exc)}},
            )
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"error": {"code": "INVALID_TOKEN", "message": "Token validation failed"}},
            )

        request.state.principal = claims
        return await call_next(request)
