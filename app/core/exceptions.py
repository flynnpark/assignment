from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class AppException(Exception):
    """프로젝트 공통 최상위 예외"""

    default_message = "애플리케이션 오류가 발생했습니다."

    def __init__(self, message: str | None = None, **kwargs: Any):
        self.message = message or self.default_message
        self.kwargs = kwargs
        super().__init__(self.message)


class EntityNotFoundError(AppException):
    """데이터를 찾을 수 없을 때 발생 (404)"""

    default_message = "요청하신 데이터를 찾을 수 없습니다."


class ConflictError(AppException):
    """데이터 충돌 또는 중복 발생 시 발생 (409)"""

    default_message = "데이터가 이미 존재하거나 버전이 일치하지 않습니다."


class InconsistentStateError(AppException):
    """비즈니스 로직 상 유효하지 않은 상태일 때 발생 (400)"""

    default_message = "잘못된 요청 또는 유효하지 않은 상태입니다."


class UnauthorizedError(AppException):
    """인증 실패 시 발생 (401)"""

    default_message = "인증에 실패하였습니다."


def configure_exceptions(app: FastAPI) -> None:
    """FastAPI 앱에 전역 예외 핸들러를 등록합니다."""

    @app.exception_handler(EntityNotFoundError)
    async def entity_not_found_handler(request: Request, exc: EntityNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": exc.message},
        )

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": exc.message},
        )

    @app.exception_handler(InconsistentStateError)
    async def inconsistent_state_handler(request: Request, exc: InconsistentStateError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message},
        )

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": exc.message},
        )

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": exc.message},
        )
