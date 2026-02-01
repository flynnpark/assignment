from fastapi import APIRouter

from app.api.v1.endpoints import inference, patients, vitals

api_router = APIRouter()

api_router.include_router(patients.router)
api_router.include_router(vitals.router)
api_router.include_router(inference.router)
