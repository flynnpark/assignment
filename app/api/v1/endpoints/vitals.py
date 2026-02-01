from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user
from app.schemas.vital import VitalCreate, VitalItem, VitalListResponse, VitalType

router = APIRouter(tags=["vitals"])


@router.post("/vitals", status_code=status.HTTP_200_OK)
def create_or_update_vital(
    vital_in: VitalCreate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> dict[str, str]:
    return {"message": "Vital data processed successfully", "status": "upserted"}


@router.get("/patients/{patient_id}/vitals", response_model=VitalListResponse)
def read_vitals(
    patient_id: Annotated[str, Query(title="환자 ID", description="조회할 환자의 고유 식별자")],
    from_date: Annotated[
        datetime,
        Query(
            alias="from",
            title="시작 일시",
            description="조회 시작 시간 (ISO 8601)",
            examples=["2025-12-01T00:00:00Z"],
        ),
    ],
    to_date: Annotated[
        datetime,
        Query(
            alias="to",
            title="종료 일시",
            description="조회 종료 시간 (ISO 8601)",
            examples=["2025-12-31T23:59:59Z"],
        ),
    ],
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    vital_type: Annotated[
        VitalType | None,
        Query(title="Vital 유형", description="특정 유형만 필터링 (선택 사항)"),
    ] = None,
) -> VitalListResponse:
    mock_items = [
        VitalItem(
            recorded_at=datetime(2025, 12, 1, 10, 15, 0, tzinfo=UTC),
            value=110.0,
        ),
        VitalItem(
            recorded_at=datetime(2025, 12, 1, 11, 0, 0, tzinfo=UTC),
            value=112.0,
        ),
    ]

    return VitalListResponse(patient_id=patient_id, vital_type=vital_type, items=mock_items)
