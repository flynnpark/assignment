from datetime import datetime
from typing import Any, Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dto.vital import VitalDTO
from app.models.enums import VitalType
from app.models.vital import VitalModel


class VitalRepository(Protocol):
    async def get_by_composite_key(
        self, patient_id: str, recorded_at: datetime, vital_type: VitalType
    ) -> VitalDTO | None: ...

    async def create(self, data: dict[str, Any]) -> VitalDTO: ...

    async def update(
        self, patient_id: str, recorded_at: datetime, vital_type: VitalType, data: dict[str, Any], version: int
    ) -> VitalDTO: ...

    async def get_vitals_by_patient(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalDTO]: ...


class SQLAlchemyVitalRepository(VitalRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_composite_key(
        self, patient_id: str, recorded_at: datetime, vital_type: VitalType
    ) -> VitalDTO | None:
        result = await self.session.execute(
            select(VitalModel).where(
                VitalModel.patient_id == patient_id,
                VitalModel.recorded_at == recorded_at,
                VitalModel.vital_type == vital_type,
            )
        )
        model = result.scalar_one_or_none()
        return VitalDTO.model_validate(model) if model else None

    async def create(self, data: dict[str, Any]) -> VitalDTO:
        model = VitalModel(**data)
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return VitalDTO.model_validate(model)

    async def update(
        self, patient_id: str, recorded_at: datetime, vital_type: VitalType, data: dict[str, Any], version: int
    ) -> VitalDTO:
        result = await self.session.execute(
            select(VitalModel).where(
                VitalModel.patient_id == patient_id,
                VitalModel.recorded_at == recorded_at,
                VitalModel.vital_type == vital_type,
            )
        )
        model = result.scalar_one()
        model.version = version
        for key, value in data.items():
            setattr(model, key, value)

        await self.session.flush()
        await self.session.refresh(model)
        return VitalDTO.model_validate(model)

    async def get_vitals_by_patient(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalDTO]:
        query = select(VitalModel).where(VitalModel.patient_id == patient_id)
        if from_at:
            query = query.where(VitalModel.recorded_at >= from_at)
        if to_at:
            query = query.where(VitalModel.recorded_at <= to_at)
        if vital_type:
            query = query.where(VitalModel.vital_type == vital_type)

        result = await self.session.execute(query.order_by(VitalModel.recorded_at.asc()))
        return [VitalDTO.model_validate(m) for m in result.scalars().all()]
