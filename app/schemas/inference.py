from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import RiskLevel


class VitalRiskRequest(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID", description="위험도 분석을 수행할 환자의 고유 ID")]


class VitalRiskResponse(BaseModel):
    patient_id: Annotated[str, Field(title="환자 ID")]
    risk_level: Annotated[RiskLevel, Field(title="위험 등급")]
    triggered_rules: Annotated[list[str], Field(title="충족된 위험 규칙 리스트")]
    vital_averages: Annotated[dict[str, float], Field(title="유형별 Vital 평균값")]
    data_points_analyzed: Annotated[int, Field(title="분석된 데이터 포인트 수")]
    time_range: Annotated[dict[str, datetime], Field(title="분석 대상 시간 범위")]
    evaluated_at: Annotated[datetime, Field(title="분석 수행 시점")]

    model_config = ConfigDict(from_attributes=True)
