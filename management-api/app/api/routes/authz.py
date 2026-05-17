from fastapi import APIRouter, Depends

from app.api.deps import get_current_principal

router = APIRouter(tags=["auth"])


@router.get("/api/me")
def me(principal: dict = Depends(get_current_principal)) -> dict:
    return {
        "sub": principal.get("sub"),
        "preferred_username": principal.get("preferred_username"),
        "email": principal.get("email"),
        "roles": principal.get("realm_access", {}).get("roles", []),
        "groups": principal.get("groups", []),
    }
