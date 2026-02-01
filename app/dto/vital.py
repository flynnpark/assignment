from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import VitalType


class VitalDTO(BaseModel):
    patient_id: str
    recorded_at: datetime
    vital_type: VitalType
    value: float
    version: int

    model_config = ConfigDict(from_attributes=True)
