from typing import Any, Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dto.patient import PatientDTO
from app.models.patient import PatientModel
from app.schemas.patient import PatientCreate


class PatientRepository(Protocol):
    async def get_by_patient_id(self, patient_id: str) -> PatientDTO | None: ...
    async def create(self, patient_in: PatientCreate) -> PatientDTO: ...
    async def update(self, patient_id: str, data: dict[str, Any], version: int) -> PatientDTO: ...


class SQLAlchemyPatientRepository(PatientRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_patient_id(self, patient_id: str) -> PatientDTO | None:
        result = await self.session.execute(select(PatientModel).where(PatientModel.patient_id == patient_id))
        model = result.scalar_one_or_none()
        return PatientDTO.model_validate(model) if model else None

    async def create(self, patient_in: PatientCreate) -> PatientDTO:
        model = PatientModel(
            patient_id=patient_in.patient_id,
            name=patient_in.name,
            gender=patient_in.gender,
            birth_date=patient_in.birth_date,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return PatientDTO.model_validate(model)

    async def update(self, patient_id: str, data: dict[str, Any], version: int) -> PatientDTO:
        # 모델을 다시 가져옴 (인스턴스 기반 업데이트를 통한 낙관적 락 활성화)
        result = await self.session.execute(select(PatientModel).where(PatientModel.patient_id == patient_id))
        model = result.scalar_one()

        # 버전 설정 및 필드 업데이트
        model.version = version
        for key, value in data.items():
            setattr(model, key, value)

        await self.session.flush()
        await self.session.refresh(model)
        return PatientDTO.model_validate(model)
