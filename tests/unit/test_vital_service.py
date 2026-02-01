from datetime import datetime

import pytest
from dishka import AsyncContainer

from app.core.exceptions import ConflictError, EntityNotFoundError
from app.models.enums import VitalType
from app.services.patient import PatientService
from app.services.vital import VitalService
from tests.factories import TestDataFactory


@pytest.mark.asyncio
async def test_vital_service_upsert_logic(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as req:
        vit_service = await req.get(VitalService)
        pat_service = await req.get(PatientService)

        # 1. 환자 미등록 시 실패
        vital_in = factory.create_vital_in(patient_id="NON_EXISTENT")
        with pytest.raises(EntityNotFoundError):
            await vit_service.upsert_vital(vital_in)

        # 2. 환자 등록 후 최초 생성
        pid = "VITAL_UNIT_P1"
        await pat_service.create_patient(factory.create_patient_in(patient_id=pid))

        now = datetime.now()
        dto1 = await vit_service.upsert_vital(factory.create_vital_in(patient_id=pid, recorded_at=now))
        assert dto1.version == 1

        # 3. 업데이트 (성공)
        # 같은 recorded_at을 사용해야 업데이트가 발생함
        vital_update = factory.create_vital_in(patient_id=pid, recorded_at=now, value=90.0, version=1)
        dto2 = await vit_service.upsert_vital(vital_update)
        assert dto2.value == 90.0
        assert dto2.version == 2

        # 4. 버전 불일치 시 실패
        with pytest.raises(ConflictError):
            await vit_service.upsert_vital(factory.create_vital_in(patient_id=pid, recorded_at=now, version=1))


@pytest.mark.asyncio
async def test_get_patient_vitals_unit(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as req:
        vit_service = await req.get(VitalService)
        pat_service = await req.get(PatientService)

        pid = "VITAL_UNIT_P2"
        await pat_service.create_patient(factory.create_patient_in(patient_id=pid))

        # 여러 데이터 입력
        await vit_service.upsert_vital(factory.create_vital_in(pid, vital_type=VitalType.HR, value=70.0))
        await vit_service.upsert_vital(factory.create_vital_in(pid, vital_type=VitalType.SBP, value=120.0))

        vitals = await vit_service.get_patient_vitals(pid)
        assert len(vitals) == 2

        # 타입 필터링
        hr_vitals = await vit_service.get_patient_vitals(pid, vital_type=VitalType.HR)
        assert len(hr_vitals) == 1
        assert hr_vitals[0].vital_type == VitalType.HR
