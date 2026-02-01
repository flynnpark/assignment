from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Path, Query, status

from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.schemas.vital import VitalQueryFilter, VitalQueryItem, VitalQueryResult
from app.services.patient import PatientService
from app.services.vital import VitalService

router = APIRouter(prefix="/patients", tags=["patients"], route_class=DishkaRoute)


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_in: PatientCreate,
    service: FromDishka[PatientService],
) -> PatientResponse:
    dto = await service.create_patient(patient_in)
    return PatientResponse.model_validate(dto)


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: Annotated[str, Path(title="환자 ID")],
    patient_in: PatientUpdate,
    service: FromDishka[PatientService],
) -> PatientResponse:
    dto = await service.update_patient(patient_id, patient_in)
    return PatientResponse.model_validate(dto)


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: Annotated[str, Path(title="환자 ID")],
    service: FromDishka[PatientService],
) -> PatientResponse:
    dto = await service.get_patient(patient_id)
    return PatientResponse.model_validate(dto)


@router.get("/{patient_id}/vitals", response_model=VitalQueryResult)
async def get_patient_vitals(
    patient_id: Annotated[str, Path(title="환자 ID")],
    service: FromDishka[VitalService],
    query_filter: Annotated[VitalQueryFilter, Query()],
) -> VitalQueryResult:
    vitals_dto = await service.get_patient_vitals(
        patient_id=patient_id,
        from_at=query_filter.from_at,
        to_at=query_filter.to_at,
        vital_type=query_filter.vital_type,
    )
    return VitalQueryResult(
        patient_id=patient_id,
        vital_type=query_filter.vital_type,
        items=[VitalQueryItem.model_validate(v) for v in vitals_dto],
    )
