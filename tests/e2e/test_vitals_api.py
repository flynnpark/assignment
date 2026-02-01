from datetime import datetime

import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.vital import VitalQueryResult


@pytest.mark.asyncio
async def test_vitals_full_flow_e2e(client: AsyncClient) -> None:
    patient_id = "V_FLOW_P1"
    await client.post(
        "/api/v1/patients/",
        json={"patient_id": patient_id, "name": "테스트", "gender": "F", "birth_date": "1990-01-01"},
    )

    recorded_at = "2025-12-01T10:00:00"

    # 1. INSERT
    vital_in = {"patient_id": patient_id, "recorded_at": recorded_at, "vital_type": "HR", "value": 80.0, "version": 1}
    resp1 = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp1.status_code == status.HTTP_201_CREATED

    # 2. UPDATE (동일 키, 버전 매칭)
    vital_in["value"] = 100.0
    resp2 = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp2.status_code == status.HTTP_201_CREATED
    assert resp2.json()["version"] == 2

    # 3. CONFLICT (이전 버전 1로 업데이트 시도)
    vital_in["value"] = 120.0
    vital_in["version"] = 1
    resp3 = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp3.status_code == status.HTTP_409_CONFLICT

    # 4. 조회 (Filter)
    query_params = {"from": "2025-12-01T00:00:00", "to": "2025-12-01T23:59:59", "vital_type": "HR"}
    resp_list = await client.get(f"/api/v1/patients/{patient_id}/vitals", params=query_params)
    assert resp_list.status_code == status.HTTP_200_OK
    data = VitalQueryResult.model_validate(resp_list.json())
    assert len(data.items) == 1
    assert data.items[0].value == 100.0


@pytest.mark.asyncio
async def test_upsert_vital_unregistered_patient(client: AsyncClient) -> None:
    vital_in = {
        "patient_id": "NOT_REGISTERED",
        "recorded_at": datetime.now().isoformat(),
        "vital_type": "BT",
        "value": 36.5,
        "version": 1,
    }
    resp = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp.status_code == status.HTTP_404_NOT_FOUND
