import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_calculate_vital_risk_e2e(client: AsyncClient) -> None:
    # 1. 환자 생성
    pid = "INF_E2E_P1"
    await client.post(
        "/api/v1/patients/",
        json={"patient_id": pid, "name": "테스트", "gender": "M", "birth_date": "1990-01-01"},
    )

    # 2. Vital 데이터 입력
    await client.post(
        "/api/v1/vitals/",
        json={
            "patient_id": pid,
            "recorded_at": "2025-12-01T10:00:00",
            "vital_type": "HR",
            "value": 150.0,
            "version": 1,
        },
    )

    # 3. 위험도 분석 요청
    response = await client.post("/api/v1/inference/vital-risk", json={"patient_id": pid})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["patient_id"] == pid
    assert "risk_level" in data
    assert "vital_averages" in data
