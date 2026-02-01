from datetime import datetime, timedelta

import pytest
from dishka import AsyncContainer

from app.models.enums import RiskLevel, VitalType
from app.services.inference import InferenceService
from app.services.patient import PatientService
from app.services.vital import VitalService
from tests.factories import TestDataFactory


@pytest.mark.asyncio
async def test_service_calculate_vital_risk(test_container: AsyncContainer, factory: type[TestDataFactory]) -> None:
    async with test_container() as request_container:
        inf_service = await request_container.get(InferenceService)
        pat_service = await request_container.get(PatientService)
        vit_service = await request_container.get(VitalService)

        patient_id = "INF_P1"
        await pat_service.create_patient(factory.create_patient_in(patient_id=patient_id))

        now = datetime.now()

        # 1. 정상 상태 (LOW)
        await vit_service.upsert_vital(
            factory.create_vital_in(patient_id=patient_id, recorded_at=now - timedelta(hours=1))
        )

        dto = await inf_service.calculate_vital_risk(patient_id)
        assert dto.risk_level == RiskLevel.LOW

        # 2. 고위험군 데이터 추가
        await vit_service.upsert_vital(
            factory.create_vital_in(
                patient_id=patient_id,
                recorded_at=now - timedelta(minutes=10),
                vital_type=VitalType.HR,
                value=200.0,
            )
        )
        await vit_service.upsert_vital(
            factory.create_vital_in(
                patient_id=patient_id,
                recorded_at=now - timedelta(minutes=5),
                vital_type=VitalType.SBP,
                value=80.0,
            )
        )
        await vit_service.upsert_vital(
            factory.create_vital_in(
                patient_id=patient_id,
                recorded_at=now,
                vital_type=VitalType.SpO2,
                value=85.0,
            )
        )

        dto_high = await inf_service.calculate_vital_risk(patient_id)
        assert dto_high.risk_level == RiskLevel.HIGH
        assert len(dto_high.triggered_rules) == 3
