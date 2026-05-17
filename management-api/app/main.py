from fastapi import FastAPI

from app.api.routes.applications import router as applications_router
from app.api.routes.environments import router as environments_router
from app.api.routes.authz import router as authz_router
from app.api.routes.health import router as health_router
from app.api.routes.role_bindings import router as role_bindings_router
from app.auth.token_validator import TokenValidator
from app.core.config import get_settings
from app.middleware.auth import AuthMiddleware

settings = get_settings()
token_validator = TokenValidator(settings)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)

app.add_middleware(
    AuthMiddleware,
    auth_enabled=settings.auth_enabled,
    token_validator=token_validator,
    public_paths={
        "/",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/health",
        "/api/ready",
    },
)

app.include_router(health_router)
app.include_router(authz_router)
app.include_router(applications_router)
app.include_router(environments_router)
app.include_router(role_bindings_router)


@app.get("/")
def root() -> dict:
    return {"service": "management-api", "status": "ok"}
