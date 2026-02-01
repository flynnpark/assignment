from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import VitalType


class VitalBase(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID", description="환자 고유 식별자")]
    recorded_at: Annotated[datetime, Field(title="측정 시간", description="생체 신호 측정 시점")]
    vital_type: Annotated[
        VitalType,
        Field(
            title="Vital 유형",
            description=f"{', '.join([t.value for t in VitalType])} 중 하나",
        ),
    ]
    value: Annotated[float, Field(title="측정값", description="생체 신호 측정값", ge=0)]


class VitalCreate(VitalBase):
    version: Annotated[int, Field(title="버전", description="수정 시 낙관적 락을 위한 버전 정보", ge=1)]


class VitalResponse(VitalBase):
    version: Annotated[int, Field(title="버전")]
    model_config = ConfigDict(from_attributes=True)


class VitalQueryItem(BaseModel):
    recorded_at: Annotated[datetime, Field(title="측정 시간")]
    value: Annotated[float, Field(title="측정값")]

    model_config = ConfigDict(from_attributes=True)


class VitalQueryFilter(BaseModel):
    """Vital 데이터 조회를 위한 필터 조건"""

    from_at: Annotated[datetime, Field(alias="from", title="시작 시간")]
    to_at: Annotated[datetime, Field(alias="to", title="종료 시간")]
    vital_type: Annotated[VitalType | None, Field(title="Vital 유형")] = None


class VitalQueryResult(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID")]
    vital_type: Annotated[VitalType | None, Field(title="Vital 유형")] = None
    items: Annotated[list[VitalQueryItem], Field(title="생체 신호 목록")]
