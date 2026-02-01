from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import PatientModel


class PatientRepository(Protocol):
    async def get_by_patient_id(self, patient_id: str) -> PatientModel | None: ...
    async def create(self, patient: PatientModel) -> PatientModel: ...
    async def update(self, patient: PatientModel) -> PatientModel: ...


class SQLAlchemyPatientRepository(PatientRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_patient_id(self, patient_id: str) -> PatientModel | None:
        result = await self.session.execute(select(PatientModel).where(PatientModel.patient_id == patient_id))
        return result.scalar_one_or_none()

    async def create(self, patient: PatientModel) -> PatientModel:
        self.session.add(patient)
        return patient

    async def update(self, patient: PatientModel) -> PatientModel:
        self.session.add(patient)
        return patient
