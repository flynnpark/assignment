from datetime import datetime
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import VitalType
from app.models.vital import VitalModel


class VitalRepository(Protocol):
    async def get_by_composite_key(
        self, patient_id: str, recorded_at: datetime, vital_type: str
    ) -> VitalModel | None: ...

    async def upsert(self, vital: VitalModel) -> VitalModel: ...

    async def get_vitals_by_patient(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalModel]: ...


class SQLAlchemyVitalRepository(VitalRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_composite_key(self, patient_id: str, recorded_at: datetime, vital_type: str) -> VitalModel | None:
        result = await self.session.execute(
            select(VitalModel).where(
                VitalModel.patient_id == patient_id,
                VitalModel.recorded_at == recorded_at,
                VitalModel.vital_type == vital_type,
            )
        )
        return result.scalar_one_or_none()

    async def upsert(self, vital: VitalModel) -> VitalModel:
        self.session.add(vital)
        return vital

    async def get_vitals_by_patient(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalModel]:
        query = select(VitalModel).where(VitalModel.patient_id == patient_id)
        if from_at:
            query = query.where(VitalModel.recorded_at >= from_at)
        if to_at:
            query = query.where(VitalModel.recorded_at <= to_at)
        if vital_type:
            query = query.where(VitalModel.vital_type == vital_type)

        result = await self.session.execute(query.order_by(VitalModel.recorded_at.asc()))
        return list(result.scalars().all())
