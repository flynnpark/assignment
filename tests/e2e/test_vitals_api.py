import uuid

import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.vital import VitalQueryResult, VitalResponse


@pytest.fixture
async def test_patient_id(client: AsyncClient) -> str:
    patient_id = f"VITAL_TEST_{uuid.uuid4().hex[:8]}"
    await client.post(
        "/api/v1/patients/",
        json={
            "patient_id": patient_id,
            "name": "테스트",
            "gender": "F",
            "birth_date": "1990-01-01",
        },
    )
    return patient_id


@pytest.mark.asyncio
async def test_create_vital_success(client: AsyncClient, test_patient_id: str) -> None:
    vital_in = {
        "patient_id": test_patient_id,
        "recorded_at": "2025-12-01T10:00:00",
        "vital_type": "HR",
        "value": 80.0,
        "version": 1,
    }
    response = await client.post("/api/v1/vitals/", json=vital_in)
    assert response.status_code == status.HTTP_201_CREATED
    data = VitalResponse.model_validate(response.json())
    assert data.version == 1


@pytest.mark.asyncio
async def test_update_vital_success(client: AsyncClient, test_patient_id: str) -> None:
    recorded_at = "2025-12-01T11:00:00"
    vital_in = {
        "patient_id": test_patient_id,
        "recorded_at": recorded_at,
        "vital_type": "RR",
        "value": 15.0,
        "version": 1,
    }
    # 1. 생성
    resp1 = await client.post("/api/v1/vitals/", json=vital_in)
    current_version = resp1.json()["version"]

    # 2. 업데이트 (값을 다르게 주어야 실제로 UPDATE 쿼리가 발생함)
    vital_in["value"] = 20.0
    vital_in["version"] = current_version
    response = await client.post("/api/v1/vitals/", json=vital_in)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["version"] == current_version + 1


@pytest.mark.asyncio
async def test_upsert_vital_conflict(client: AsyncClient, test_patient_id: str) -> None:
    recorded_at = "2025-12-01T12:00:00"
    vital_in = {
        "patient_id": test_patient_id,
        "recorded_at": recorded_at,
        "vital_type": "SBP",
        "value": 120.0,
        "version": 1,
    }
    # 1. 생성 (v1)
    resp1 = await client.post("/api/v1/vitals/", json=vital_in)
    v1 = resp1.json()["version"]

    # 2. 업데이트 성공 (v1 -> v2) - 값을 다르게 설정
    vital_in["value"] = 125.0
    vital_in["version"] = v1
    resp2 = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp2.status_code == status.HTTP_201_CREATED
    v2 = resp2.json()["version"]
    assert v2 == v1 + 1

    # 3. 구 버전(v1)으로 업데이트 시도 -> 409
    vital_in["value"] = 130.0
    vital_in["version"] = v1
    response = await client.post("/api/v1/vitals/", json=vital_in)
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio
async def test_get_vitals_filter(client: AsyncClient, test_patient_id: str) -> None:
    for i in range(3):
        await client.post(
            "/api/v1/vitals/",
            json={
                "patient_id": test_patient_id,
                "recorded_at": f"2025-12-01T10:0{i}:00",
                "vital_type": "BT",
                "value": 36.0 + i,
                "version": 1,
            },
        )

    query_params = {
        "from": "2025-12-01T10:00:00",
        "to": "2025-12-01T10:01:00",
        "vital_type": "BT",
    }
    response = await client.get(f"/api/v1/patients/{test_patient_id}/vitals", params=query_params)
    assert response.status_code == status.HTTP_200_OK
    data = VitalQueryResult.model_validate(response.json())
    assert len(data.items) == 2


@pytest.mark.asyncio
async def test_upsert_vital_unregistered_patient(client: AsyncClient) -> None:
    vital_in = {
        "patient_id": "NOT_REGISTERED",
        "recorded_at": "2025-12-01T10:00:00",
        "vital_type": "BT",
        "value": 36.5,
        "version": 1,
    }
    resp = await client.post("/api/v1/vitals/", json=vital_in)
    assert resp.status_code == status.HTTP_404_NOT_FOUND
