from typing import Annotated

from fastapi import Header

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError
from app.dto.auth import UserDTO


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> UserDTO:
    if not authorization:
        raise UnauthorizedError("인증 헤더가 누락되었습니다.")

    if not authorization.startswith("Bearer "):
        raise UnauthorizedError("유효하지 않은 인증 형식입니다.")

    token = authorization.split(" ")[1]
    settings = get_settings()

    if token != settings.api_token:
        raise UnauthorizedError("유효하지 않거나 만료된 토큰입니다.")

    return UserDTO(user_id="authenticated-user")
