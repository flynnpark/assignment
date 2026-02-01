from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import ConflictError, EntityNotFoundError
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
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

        existing = await self.vital_repository.get_by_composite_key(
            patient_id=vital_in.patient_id,
            recorded_at=vital_in.recorded_at,
            vital_type=vital_in.vital_type,
        )

        if existing:
            # 낙관적 락 명시적 검증
            if existing.version != vital_in.version:
                raise ConflictError("버전이 일치하지 않습니다.")

            # 중요: 로드된 객체의 버전을 현재 요청 버전으로 명시 (SQLAlchemy 업데이트 기준점)
            existing.version = vital_in.version
            existing.value = vital_in.value
            target = existing
        else:
            target = VitalModel(**vital_in.model_dump(exclude={"version"}), version=1)

        try:
            await self.vital_repository.upsert(target)
            await self.session.flush()
            # flush 후 즉시 DB의 값을 인스턴스에 반영 (버전 증가 포함)
            await self.session.refresh(target)
            return VitalDTO.model_validate(target)
        except StaleDataError:
            raise ConflictError("동시성 충돌이 발생했습니다.") from None

    async def get_patient_vitals(
        self,
        patient_id: str,
        from_at: datetime | None = None,
        to_at: datetime | None = None,
        vital_type: VitalType | None = None,
    ) -> list[VitalDTO]:
        if not await self.patient_repository.get_by_patient_id(patient_id):
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

        vitals = await self.vital_repository.get_vitals_by_patient(
            patient_id=patient_id, from_at=from_at, to_at=to_at, vital_type=vital_type
        )
        return [VitalDTO.model_validate(v) for v in vitals]
