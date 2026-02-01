from datetime import datetime, timedelta

import pytest
from dishka import AsyncContainer

from app.models.enums import RiskLevel, VitalType
from app.services.inference import InferenceService
from app.services.patient import PatientService
from app.services.vital import VitalService
from tests.factories import TestDataFactory


@pytest.mark.asyncio
async def test_risk_level_calculation(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        pat_service = await req.get(PatientService)
        vit_service = await req.get(VitalService)

        pid = "RISK_P1"
        await pat_service.create_patient(factory.create_patient_in(patient_id=pid))
        now = datetime.now()

        # 1. LOW (조건 0개 충족)
        # HR=100 (<=120), SBP=120 (>=90), SpO2=98 (>=90)
        await vit_service.upsert_vital(factory.create_vital_in(pid, now, VitalType.HR, 100.0))
        await vit_service.upsert_vital(factory.create_vital_in(pid, now, VitalType.SBP, 120.0))
        await vit_service.upsert_vital(factory.create_vital_in(pid, now, VitalType.SpO2, 98.0))

        dto_low = await inf_service.calculate_vital_risk(pid)
        assert dto_low.risk_level == RiskLevel.LOW
        assert len(dto_low.triggered_rules) == 0

        # 2. MEDIUM (조건 1개 충족: HR > 120)
        # HR 평균을 130으로 (기존 100 + 신규 160)
        await vit_service.upsert_vital(factory.create_vital_in(pid, now - timedelta(minutes=1), VitalType.HR, 160.0))

        dto_med = await inf_service.calculate_vital_risk(pid)
        assert dto_med.risk_level == RiskLevel.MEDIUM
        assert "HR > 120" in dto_med.triggered_rules

        # 3. HIGH (조건 3개 모두 충족)
        # SBP 평균을 80으로 (기존 120 + 신규 40)
        await vit_service.upsert_vital(factory.create_vital_in(pid, now - timedelta(minutes=1), VitalType.SBP, 40.0))
        # SpO2 평균을 85로 (기존 98 + 신규 72)
        await vit_service.upsert_vital(factory.create_vital_in(pid, now - timedelta(minutes=1), VitalType.SpO2, 72.0))

        dto_high = await inf_service.calculate_vital_risk(pid)
        assert dto_high.risk_level == RiskLevel.HIGH
        assert len(dto_high.triggered_rules) == 3


@pytest.mark.asyncio
async def test_inference_time_window(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as req:
        inf_service = await req.get(InferenceService)
        pat_service = await req.get(PatientService)
        vit_service = await req.get(VitalService)

        pid = "TIME_P1"
        await pat_service.create_patient(factory.create_patient_in(patient_id=pid))

        # 현재 시간에서 25시간 전 데이터 (기본 24시간 윈도우 밖)
        past_time = datetime.now() - timedelta(hours=25)
        await vit_service.upsert_vital(
            factory.create_vital_in(pid, past_time, VitalType.HR, 200.0)  # 위험 데이터지만 범위 밖
        )

        dto = await inf_service.calculate_vital_risk(pid)
        # 윈도우 내에 데이터가 없으므로 분석된 데이터 포인트가 0이어야 함
        assert dto.data_points_analyzed == 0
        assert dto.risk_level == RiskLevel.LOW
