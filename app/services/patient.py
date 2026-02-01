from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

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
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Patient with ID {patient_in.patient_id} already exists.",
            )

        new_patient = PatientModel(
            patient_id=patient_in.patient_id,
            name=patient_in.name,
            gender=patient_in.gender,
            birth_date=patient_in.birth_date,
            version=1,
        )
        await self.repository.create(new_patient)
        await self.session.flush()  # DB에 반영하여 ID 등 생성
        return PatientDTO.model_validate(new_patient)

    @transactional
    async def update_patient(self, patient_id: str, patient_in: PatientUpdate) -> PatientDTO:
        try:
            patient = await self.repository.get_by_patient_id(patient_id)
            if not patient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Patient not found.",
                )

            if patient.version != patient_in.version:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="버전이 일치하지 않습니다. 최신 데이터를 조회한 후 다시 시도해주세요.",
                )

            patient.name = patient_in.name
            patient.gender = patient_in.gender
            patient.birth_date = patient_in.birth_date

            await self.repository.update(patient)
            await self.session.flush()  # 여기서 version_id_col이 증가함
            return PatientDTO.model_validate(patient)
        except StaleDataError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="수정 중 동시성 충돌이 발생했습니다. 다시 시도해주세요.",
            ) from None

    async def get_patient(self, patient_id: str) -> PatientDTO:
        patient = await self.repository.get_by_patient_id(patient_id)
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found.",
            )
        return PatientDTO.model_validate(patient)
