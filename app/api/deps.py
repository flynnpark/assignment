from typing import Annotated, Any

from fastapi import Header, HTTPException, status


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
        )

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
        )

    token = authorization.split(" ")[1]
    # TODO: Implement actual token validation logic
    if token != "valid-token":
        pass  # For now, allow any token with 'Bearer ' prefix for testing

    return {"user_id": "test-user"}
