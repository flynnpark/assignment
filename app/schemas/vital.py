from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

VitalType = Literal["HR", "RR", "SBP", "DBP", "SpO2", "BT"]


class VitalBase(BaseModel):
    vital_type: Annotated[VitalType, Field(title="Vital 유형", description="HR, RR, SBP, DBP, SpO2, BT 중 하나")]
    value: Annotated[float, Field(title="측정값", description="Vital 측정값")]


class VitalCreate(VitalBase):
    patient_id: Annotated[str, Field(title="환자 ID", description="환자 고유 식별자")]
    recorded_at: Annotated[datetime, Field(title="측정 일시", description="측정된 시간 (ISO 8601)")]
    version: Annotated[int, Field(title="버전", description="낙관적 락을 위한 버전 정보")]


class VitalItem(BaseModel):
    recorded_at: datetime
    value: float


class VitalListResponse(BaseModel):
    patient_id: str
    vital_type: VitalType | None = None
    items: list[VitalItem]
