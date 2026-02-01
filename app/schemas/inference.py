from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]


class InferenceRequest(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID")]


class TimeRange(BaseModel):
    from_: Annotated[datetime, Field(alias="from")]
    to: datetime


class InferenceResponse(BaseModel):
    patient_id: str
    risk_level: RiskLevel
    triggered_rules: list[str]
    vital_averages: dict[str, float]
    data_points_analyzed: int
    time_range: TimeRange
    evaluated_at: datetime
