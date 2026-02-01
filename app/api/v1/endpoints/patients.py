from datetime import datetime
from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Query, status

from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.schemas.vital import VitalQueryResult
from app.services.patient import PatientService
from app.services.vital import VitalService

router = APIRouter(prefix="/patients", tags=["patients"], route_class=DishkaRoute)


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_in: PatientCreate,
    service: FromDishka[PatientService],
) -> PatientResponse:
    patient = await service.create_patient(patient_in)
    return PatientResponse.model_validate(patient)


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    patient_in: PatientUpdate,
    service: FromDishka[PatientService],
) -> PatientResponse:
    patient = await service.update_patient(patient_id, patient_in)
    return PatientResponse.model_validate(patient)


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    service: FromDishka[PatientService],
) -> PatientResponse:
    patient = await service.get_patient(patient_id)
    return PatientResponse.model_validate(patient)


@router.get("/{patient_id}/vitals", response_model=VitalQueryResult)
async def get_patient_vitals(
    patient_id: str,
    service: FromDishka[VitalService],
    from_at: Annotated[datetime, Query(alias="from")],
    to_at: Annotated[datetime, Query(alias="to")],
    vital_type: str | None = None,
) -> VitalQueryResult:
    vitals = await service.get_patient_vitals(
        patient_id=patient_id, from_at=from_at, to_at=to_at, vital_type=vital_type
    )
    items: list[dict[str, datetime | float]] = [{"recorded_at": v.recorded_at, "value": v.value} for v in vitals]
    return VitalQueryResult(
        patient_id=patient_id,
        vital_type=vital_type,
        items=items,
    )
