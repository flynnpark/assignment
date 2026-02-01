from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

# 허용된 Vital 유형 정의
VitalType = Literal["HR", "RR", "SBP", "DBP", "SpO2", "BT"]


class VitalBase(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID", description="환자 고유 식별자")]
    recorded_at: Annotated[datetime, Field(title="측정 시간", description="생체 신호 측정 시점")]
    vital_type: Annotated[VitalType, Field(title="Vital 유형", description="HR, RR, SBP, DBP, SpO2, BT 중 하나")]
    value: Annotated[float, Field(title="측정값", description="생체 신호 측정값", ge=0)]


class VitalCreate(VitalBase):
    version: Annotated[int, Field(title="버전", description="수정 시 낙관적 락을 위한 버전 정보", ge=1)]


class VitalResponse(VitalBase):
    version: int
    model_config = ConfigDict(from_attributes=True)


class VitalQueryResult(BaseModel):
    patient_id: str
    vital_type: str | None = None
    items: list[dict[str, datetime | float]]
