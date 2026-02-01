from typing import Annotated, Any

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.schemas.inference import VitalRiskRequest, VitalRiskResponse
from app.services.inference import InferenceService

router = APIRouter(prefix="/inference", tags=["inference"], route_class=DishkaRoute)


@router.post("/vital-risk", response_model=VitalRiskResponse)
async def calculate_vital_risk(
    request: VitalRiskRequest,
    service: FromDishka[InferenceService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> VitalRiskResponse:
    dto = await service.calculate_vital_risk(request.patient_id)
    return VitalRiskResponse.model_validate(dto)
