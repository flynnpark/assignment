from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.schemas.inference import InferenceRequest, InferenceResponse, TimeRange

router = APIRouter(prefix="/inference", tags=["inference"])


@router.post("/vital-risk", response_model=InferenceResponse)
def calculate_vital_risk(
    request: InferenceRequest,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
) -> InferenceResponse:
    now = datetime.now(UTC)
    yesterday = now - timedelta(days=1)

    return InferenceResponse(
        patient_id=request.patient_id,
        risk_level="HIGH",
        triggered_rules=["HR > 120", "SBP < 90"],
        vital_averages={"HR": 135.2, "SBP": 82.5, "SpO2": 87.3},
        data_points_analyzed=48,
        time_range=TimeRange(**{"from": yesterday, "to": now}),
        evaluated_at=now,
    )
