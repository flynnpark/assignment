import uuid
from datetime import datetime, timedelta

import pytest
from dishka import AsyncContainer

from app.models.enums import RiskLevel, VitalType
from app.services.inference import InferenceService
from app.services.patient import PatientService
from app.services.vital import VitalService
from tests.factories import TestDataFactory


@pytest.fixture
async def inference_patient_id(test_container: AsyncContainer, factory: type[TestDataFactory]) -> str:
    async with test_container() as req:
        service = await req.get(PatientService)
        pid = f"RISK_TEST_{uuid.uuid4().hex[:8]}"
        await service.create_patient(factory.create_patient_in(patient_id=pid))
        return pid


@pytest.mark.asyncio
async def test_risk_level_low(
    test_container: AsyncContainer, factory: type[TestDataFactory], inference_patient_id: str
) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        vit_service = await req.get(VitalService)

        now = datetime.now()
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.HR, 80.0))

        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.risk_level == RiskLevel.LOW
        assert len(dto.triggered_rules) == 0


@pytest.mark.asyncio
async def test_risk_level_medium(
    test_container: AsyncContainer, factory: type[TestDataFactory], inference_patient_id: str
) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        vit_service = await req.get(VitalService)

        now = datetime.now()
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.HR, 150.0))

        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.risk_level == RiskLevel.MEDIUM
        assert "HR > 120" in dto.triggered_rules


@pytest.mark.asyncio
async def test_risk_level_high(
    test_container: AsyncContainer, factory: type[TestDataFactory], inference_patient_id: str
) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        vit_service = await req.get(VitalService)

        now = datetime.now()
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.HR, 150.0))
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.SBP, 80.0))
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.SpO2, 85.0))

        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.risk_level == RiskLevel.HIGH
        assert len(dto.triggered_rules) == 3


@pytest.mark.asyncio
async def test_inference_empty_data(test_container: AsyncContainer, inference_patient_id: str) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        # 데이터가 아예 없는 경우
        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.risk_level == RiskLevel.LOW
        assert dto.data_points_analyzed == 0


@pytest.mark.asyncio
async def test_risk_level_boundary_values(
    test_container: AsyncContainer, factory: type[TestDataFactory], inference_patient_id: str
) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        vit_service = await req.get(VitalService)

        now = datetime.now()
        # 경계값 테스트 (HR=120, SBP=90, SpO2=90) -> 초과/미만이 아니므로 LOW여야 함
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.HR, 120.0))
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.SBP, 90.0))
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, now, VitalType.SpO2, 90.0))

        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.risk_level == RiskLevel.LOW
        assert len(dto.triggered_rules) == 0


@pytest.mark.asyncio
async def test_inference_time_window_filtering(
    test_container: AsyncContainer, factory: type[TestDataFactory], inference_patient_id: str
) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        vit_service = await req.get(VitalService)

        past_time = datetime.now() - timedelta(hours=25)
        await vit_service.upsert_vital(factory.create_vital_in(inference_patient_id, past_time, VitalType.HR, 200.0))

        dto = await inf_service.calculate_vital_risk(inference_patient_id)
        assert dto.data_points_analyzed == 0
        assert dto.risk_level == RiskLevel.LOW
