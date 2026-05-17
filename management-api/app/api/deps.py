from fastapi import HTTPException, Request, status


def get_current_principal(request: Request) -> dict:
    principal = getattr(request.state, "principal", None)
    if principal is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return principal


def get_principal_or_system(request: Request) -> dict:
    principal = getattr(request.state, "principal", None)
    if principal is not None:
        return principal
    return {"sub": "system", "preferred_username": "system"}


def get_actor(principal: dict) -> str:
    return str(
        principal.get("preferred_username")
        or principal.get("email")
        or principal.get("sub")
        or "system"
    )
