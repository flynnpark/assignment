from typing import Annotated, Any

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user
from app.schemas.vital import VitalCreate, VitalResponse
from app.services.vital import VitalService

router = APIRouter(prefix="/vitals", tags=["vitals"], route_class=DishkaRoute)


@router.post("/", response_model=VitalResponse, status_code=status.HTTP_201_CREATED)
async def upsert_vital(
    vital_in: VitalCreate,
    service: FromDishka[VitalService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> VitalResponse:
    vital = await service.upsert_vital(vital_in)
    return VitalResponse.model_validate(vital)
