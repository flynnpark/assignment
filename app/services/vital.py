from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import ConflictError, EntityNotFoundError
from app.core.transactions import transactional
from app.dto.vital import VitalDTO
from app.models.enums import VitalType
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
        await self._ensure_patient_exists(vital_in.patient_id)

        existing = await self.vital_repository.get_by_composite_key(
            patient_id=vital_in.patient_id,
            recorded_at=vital_in.recorded_at,
            vital_type=vital_in.vital_type,
        )

        try:
            if existing:
                return await self._update_existing(existing, vital_in)
            return await self._create_new(vital_in)
        except StaleDataError:
            raise ConflictError("동시성 충돌이 발생했습니다.") from None

    async def get_patient_vitals(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalDTO]:
        await self._ensure_patient_exists(patient_id)

        return await self.vital_repository.get_vitals_by_patient(
            patient_id=patient_id, from_at=from_at, to_at=to_at, vital_type=vital_type
        )

    async def _ensure_patient_exists(self, patient_id: str) -> None:
        if not await self.patient_repository.get_by_patient_id(patient_id):
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

    async def _update_existing(self, current: VitalDTO, vital_in: VitalCreate) -> VitalDTO:
        if current.version != vital_in.version:
            raise ConflictError("버전이 일치하지 않습니다.")

        update_data = {"value": vital_in.value}
        return await self.vital_repository.update(
            vital_in.patient_id,
            vital_in.recorded_at,
            vital_in.vital_type,
            update_data,
            version=vital_in.version,
        )

    async def _create_new(self, vital_in: VitalCreate) -> VitalDTO:
        create_data = vital_in.model_dump(exclude={"version"})
        return await self.vital_repository.create(create_data)
