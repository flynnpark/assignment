from typing import Annotated

from fastapi import Header, HTTPException, status

from app.core.config import get_settings
from app.dto.auth import UserDTO


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> UserDTO:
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
    settings = get_settings()

    if token != settings.api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return UserDTO(user_id="authenticated-user")
