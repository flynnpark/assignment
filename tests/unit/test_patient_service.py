from datetime import date

import pytest
from dishka import AsyncContainer
from fastapi import HTTPException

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
        with pytest.raises(HTTPException) as exc:
            await service.create_patient(patient_in)
        assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_service_update_lock(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as request_container:
        service = await request_container.get(PatientService)

        patient_id = "UNIT_P002"
        await service.create_patient(factory.create_patient_in(patient_id=patient_id))

        # 정상 업데이트
        update_in = PatientUpdate(name="수정", gender=Gender.FEMALE, birth_date=date(1990, 1, 1), version=1)
        dto = await service.update_patient(patient_id, update_in)
        assert dto.version == 2

        # 충돌 업데이트
        with pytest.raises(HTTPException) as exc:
            await service.update_patient(patient_id, update_in)
        assert exc.value.status_code == 409
