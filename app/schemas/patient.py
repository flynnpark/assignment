from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Gender


class PatientBase(BaseModel):
    name: Annotated[str, Field(title="이름", description="환자 이름")]
    gender: Annotated[Gender, Field(title="성별", description="성별 (M/F)")]
    birth_date: Annotated[date, Field(title="생년월일", description="생년월일 (YYYY-MM-DD)")]


class PatientCreate(PatientBase):
    patient_id: Annotated[str, Field(title="환자 ID", description="환자 고유 식별자")]


class PatientUpdate(PatientBase):
    version: Annotated[int, Field(title="버전", description="낙관적 락을 위한 버전 정보 (필수)")]


class PatientResponse(PatientBase):
    patient_id: Annotated[str, Field(title="환자 ID")]
    version: Annotated[int, Field(title="버전")]

    model_config = ConfigDict(from_attributes=True)
