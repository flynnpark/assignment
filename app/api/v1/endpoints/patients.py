from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient_in: PatientCreate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> PatientResponse:
    return PatientResponse(
        patient_id=patient_in.patient_id,
        name=patient_in.name,
        gender=patient_in.gender,
        birth_date=patient_in.birth_date,
        version=1,
    )


@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: str,
    patient_in: PatientUpdate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> PatientResponse:
    current_version_in_db = 2  # TODO: Fetch actual version from DB

    if patient_in.version != current_version_in_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="버전이 일치하지 않습니다. 최신 데이터를 조회한 후 다시 시도해주세요.",
        )

    return PatientResponse(
        patient_id=patient_id,
        name=patient_in.name,
        gender=patient_in.gender,
        birth_date=patient_in.birth_date,
        version=patient_in.version + 1,
    )
