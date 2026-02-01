from datetime import date

from pydantic import BaseModel, ConfigDict

from app.models.enums import Gender


class PatientDTO(BaseModel):
    patient_id: str
    name: str
    gender: Gender
    birth_date: date
    version: int

    model_config = ConfigDict(from_attributes=True)
