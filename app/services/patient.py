from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import ConflictError, EntityNotFoundError, InconsistentStateError
from app.core.transactions import transactional
from app.dto.patient import PatientDTO
from app.models.patient import PatientModel
from app.repositories.patient import PatientRepository
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    def __init__(self, repository: PatientRepository, session: AsyncSession) -> None:
        self.repository = repository
        self.session = session

    @transactional
    async def create_patient(self, patient_in: PatientCreate) -> PatientDTO:
        existing_patient = await self.repository.get_by_patient_id(patient_in.patient_id)
        if existing_patient:
            raise InconsistentStateError("이미 존재하는 환자 ID입니다.")

        new_patient = PatientModel(
            patient_id=patient_in.patient_id,
            name=patient_in.name,
            gender=patient_in.gender,
            birth_date=patient_in.birth_date,
            version=1,
        )
        await self.repository.create(new_patient)
        await self.session.flush()
        await self.session.refresh(new_patient)
        return PatientDTO.model_validate(new_patient)

    @transactional
    async def update_patient(self, patient_id: str, patient_in: PatientUpdate) -> PatientDTO:
        try:
            patient = await self.repository.get_by_patient_id(patient_id)
            if not patient:
                raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

            if patient.version != patient_in.version:
                raise ConflictError("버전이 일치하지 않습니다. 최신 데이터를 조회한 후 다시 시도해주세요.")

            patient.name = patient_in.name
            patient.gender = patient_in.gender
            patient.birth_date = patient_in.birth_date

            await self.repository.update(patient)
            await self.session.flush()
            await self.session.refresh(patient)
            return PatientDTO.model_validate(patient)
        except StaleDataError:
            raise ConflictError("수정 중 동시성 충돌이 발생했습니다.") from None

    async def get_patient(self, patient_id: str) -> PatientDTO:
        patient = await self.repository.get_by_patient_id(patient_id)
        if not patient:
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")
        return PatientDTO.model_validate(patient)
