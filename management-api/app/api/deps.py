from fastapi import HTTPException, Request, status


def get_current_principal(request: Request) -> dict:
    principal = getattr(request.state, "principal", None)
    if principal is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return principal
