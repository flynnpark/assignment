from typing import Annotated

from fastapi import Header

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError
from app.dto.auth import UserDTO


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> UserDTO:
    if not authorization:
        raise UnauthorizedError("Authorization header missing")

    if not authorization.startswith("Bearer "):
        raise UnauthorizedError("Invalid authorization header format")

    token = authorization.split(" ")[1]
    settings = get_settings()

    if token != settings.api_token:
        raise UnauthorizedError("Invalid or expired token")

    return UserDTO(user_id="authenticated-user")
