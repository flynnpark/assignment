from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import RiskLevel


class VitalRiskDTO(BaseModel):
    patient_id: str
    risk_level: RiskLevel
    triggered_rules: list[str]
    vital_averages: dict[str, float]
    data_points_analyzed: int
    time_range: dict[str, datetime]
    evaluated_at: datetime

    model_config = ConfigDict(from_attributes=True)
