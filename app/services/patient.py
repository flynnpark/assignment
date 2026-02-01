from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import ConflictError, EntityNotFoundError, InconsistentStateError
from app.core.transactions import transactional
from app.dto.patient import PatientDTO
from app.repositories.patient import PatientRepository
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    def __init__(self, repository: PatientRepository, session: AsyncSession) -> None:
        self.repository = repository
        self.session = session

    @transactional
    async def create_patient(self, patient_in: PatientCreate) -> PatientDTO:
        if await self.repository.get_by_patient_id(patient_in.patient_id):
            raise InconsistentStateError("이미 존재하는 환자 ID입니다.")

        return await self.repository.create(patient_in)

    @transactional
    async def update_patient(self, patient_id: str, patient_in: PatientUpdate) -> PatientDTO:
        try:
            current = await self.repository.get_by_patient_id(patient_id)
            if not current:
                raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

            if current.version != patient_in.version:
                raise ConflictError("버전이 일치하지 않습니다. 최신 데이터를 조회한 후 다시 시도해주세요.")

            # 필드 업데이트 위임
            update_data = patient_in.model_dump(exclude={"version"})
            return await self.repository.update(patient_id, update_data, version=patient_in.version)

        except StaleDataError:
            raise ConflictError("수정 중 동시성 충돌이 발생했습니다.") from None

    async def get_patient(self, patient_id: str) -> PatientDTO:
        patient = await self.repository.get_by_patient_id(patient_id)
        if not patient:
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")
        return patient
