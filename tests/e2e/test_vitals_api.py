import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.vital import VitalResponse


@pytest.mark.asyncio
async def test_upsert_vital_e2e(client: AsyncClient) -> None:
    # 환자 먼저 생성
    patient_id = "VITAL_E2E_P1"
    await client.post(
        "/api/v1/patients/", json={"patient_id": patient_id, "name": "환자", "gender": "M", "birth_date": "1990-01-01"}
    )

    # 1. Vital 최초 입력 (v1)
    vital_data = {
        "patient_id": patient_id,
        "recorded_at": "2025-12-01T10:00:00Z",
        "vital_type": "HR",
        "value": 80.0,
        "version": 1,
    }
    resp1 = await client.post("/api/v1/vitals/", json=vital_data)
    assert resp1.status_code == status.HTTP_201_CREATED

    # 2. Vital 수정 (v1 -> v2)
    vital_data["value"] = 95.0
    resp2 = await client.post("/api/v1/vitals/", json=vital_data)
    assert resp2.status_code == status.HTTP_201_CREATED  # UPSERT 성공

    res_dto = VitalResponse.model_validate(resp2.json())
    assert res_dto.value == 95.0
    assert res_dto.version == 2
