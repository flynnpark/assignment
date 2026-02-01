from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.api.v1.endpoints import inference, patients, vitals

api_router = APIRouter()

# 모든 v1 엔드포인트에 대해 인증 의존성 적용
api_router.include_router(patients.router, dependencies=[Depends(get_current_user)])
api_router.include_router(vitals.router, dependencies=[Depends(get_current_user)])
api_router.include_router(inference.router, dependencies=[Depends(get_current_user)])
