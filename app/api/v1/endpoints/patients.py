from datetime import datetime
from typing import Annotated, Any

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user
from app.models.enums import VitalType
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.schemas.vital import VitalQueryItem, VitalQueryResult
from app.services.patient import PatientService
from app.services.vital import VitalService

router = APIRouter(prefix="/patients", tags=["patients"], route_class=DishkaRoute)


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_in: PatientCreate,
    service: FromDishka[PatientService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> PatientResponse:
    dto = await service.create_patient(patient_in)
    return PatientResponse.model_validate(dto)


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    patient_in: PatientUpdate,
    service: FromDishka[PatientService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> PatientResponse:
    dto = await service.update_patient(patient_id, patient_in)
    return PatientResponse.model_validate(dto)


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    service: FromDishka[PatientService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> PatientResponse:
    dto = await service.get_patient(patient_id)
    return PatientResponse.model_validate(dto)


@router.get("/{patient_id}/vitals", response_model=VitalQueryResult)
async def get_patient_vitals(
    patient_id: str,
    service: FromDishka[VitalService],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    from_at: Annotated[datetime, Query(alias="from")],
    to_at: Annotated[datetime, Query(alias="to")],
    vital_type: VitalType | None = None,
) -> VitalQueryResult:
    vitals_dto = await service.get_patient_vitals(
        patient_id=patient_id, from_at=from_at, to_at=to_at, vital_type=vital_type
    )
    return VitalQueryResult(
        patient_id=patient_id,
        vital_type=vital_type,
        items=[VitalQueryItem.model_validate(v) for v in vitals_dto],
    )
