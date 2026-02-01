from datetime import date

import pytest
from dishka import AsyncContainer

from app.core.exceptions import ConflictError, EntityNotFoundError, InconsistentStateError
from app.dto.patient import PatientDTO
from app.models.enums import Gender
from app.schemas.patient import PatientUpdate
from app.services.patient import PatientService
from tests.factories import TestDataFactory


@pytest.mark.asyncio
async def test_service_create_patient(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as request_container:
        service = await request_container.get(PatientService)

        patient_in = factory.create_patient_in(patient_id="UNIT_P001")

        # 생성 성공
        dto = await service.create_patient(patient_in)
        assert isinstance(dto, PatientDTO)
        assert dto.patient_id == patient_in.patient_id

        # 중복 생성 에러
        with pytest.raises(InconsistentStateError):
            await service.create_patient(patient_in)


@pytest.mark.asyncio
async def test_service_get_patient(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as req:
        service = await req.get(PatientService)
        pid = "UNIT_P_GET"
        await service.create_patient(factory.create_patient_in(patient_id=pid))

        # 성공
        dto = await service.get_patient(pid)
        assert dto.patient_id == pid

        # 실패 (Not Found)
        with pytest.raises(EntityNotFoundError):
            await service.get_patient("NON_EXISTENT")


@pytest.mark.asyncio
async def test_service_update_patient_scenarios(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as request_container:
        service = await request_container.get(PatientService)

        pid = "UNIT_P_UP"
        await service.create_patient(factory.create_patient_in(patient_id=pid))

        # 1. 정상 업데이트
        update_in = PatientUpdate(name="수정", gender=Gender.FEMALE, birth_date=date(1990, 1, 1), version=1)
        dto = await service.update_patient(pid, update_in)
        assert dto.version == 2

        # 2. 버전 충돌
        with pytest.raises(ConflictError):
            await service.update_patient(pid, update_in)  # 여전히 v1으로 요청

        # 3. 환자 없음
        with pytest.raises(EntityNotFoundError):
            await service.update_patient("NON_EXISTENT", update_in)
