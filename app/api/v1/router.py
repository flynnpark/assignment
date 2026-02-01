from fastapi import APIRouter, Depends, FastAPI

from app.api.deps import get_current_user
from app.api.v1.endpoints import inference, patients, vitals
from app.core.config import get_settings

api_router = APIRouter()

# v1 엔드포인트 등록
api_router.include_router(patients.router, dependencies=[Depends(get_current_user)])
api_router.include_router(vitals.router, dependencies=[Depends(get_current_user)])
api_router.include_router(inference.router, dependencies=[Depends(get_current_user)])


def configure_router(app: FastAPI) -> None:
    """FastAPI 앱에 라우터를 등록하고 초기 경로를 설정합니다."""
    settings = get_settings()
    app.include_router(api_router, prefix=settings.api_v1_str)

    @app.get("/", tags=["health"])
    def read_root() -> dict[str, str]:
        return {"message": "Aitrics Assignment API is running"}
