from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.transactions import transactional
from app.dto.vital import VitalDTO
from app.models.enums import VitalType
from app.models.vital import VitalModel
from app.repositories.patient import PatientRepository
from app.repositories.vital import VitalRepository
from app.schemas.vital import VitalCreate


class VitalService:
    def __init__(
        self,
        vital_repository: VitalRepository,
        patient_repository: PatientRepository,
        session: AsyncSession,
    ) -> None:
        self.vital_repository = vital_repository
        self.patient_repository = patient_repository
        self.session = session

    @transactional
    async def upsert_vital(self, vital_in: VitalCreate) -> VitalDTO:
        if not await self.patient_repository.get_by_patient_id(vital_in.patient_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with ID {vital_in.patient_id} not found.",
            )

        existing = await self.vital_repository.get_by_composite_key(
            patient_id=vital_in.patient_id,
            recorded_at=vital_in.recorded_at,
            vital_type=vital_in.vital_type,
        )

        if existing:
            if existing.version != vital_in.version:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="버전이 일치하지 않습니다. 최신 데이터를 조회한 후 다시 시도해주세요.",
                )
            existing.value = vital_in.value
            target = existing
        else:
            target = VitalModel(**vital_in.model_dump(exclude={"version"}), version=1)

        try:
            await self.vital_repository.upsert(target)
            await self.session.flush()  # version 증가 반영
            return VitalDTO.model_validate(target)
        except StaleDataError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="수정 중 동시성 충돌이 발생했습니다. 다시 시도해주세요.",
            ) from None

    async def get_patient_vitals(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalDTO]:
        if not await self.patient_repository.get_by_patient_id(patient_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found.")

        vitals = await self.vital_repository.get_vitals_by_patient(
            patient_id=patient_id, from_at=from_at, to_at=to_at, vital_type=vital_type
        )
        return [VitalDTO.model_validate(v) for v in vitals]
