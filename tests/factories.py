from datetime import date, datetime

from app.models.enums import Gender, VitalType
from app.schemas.patient import PatientCreate
from app.schemas.vital import VitalCreate


class TestDataFactory:
    @staticmethod
    def create_patient_in(
        patient_id: str = "P001",
        name: str = "홍길동",
        gender: Gender = Gender.MALE,
        birth_date: date = date(1990, 1, 1),
    ) -> PatientCreate:
        return PatientCreate(patient_id=patient_id, name=name, gender=gender, birth_date=birth_date)

    @staticmethod
    def create_vital_in(
        patient_id: str,
        recorded_at: datetime | None = None,
        vital_type: VitalType = VitalType.HR,
        value: float = 80.0,
        version: int = 1,
    ) -> VitalCreate:
        return VitalCreate(
            patient_id=patient_id,
            recorded_at=recorded_at or datetime.now(),
            vital_type=vital_type,
            value=value,
            version=version,
        )
