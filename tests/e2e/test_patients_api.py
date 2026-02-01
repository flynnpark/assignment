import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.patient import PatientResponse


@pytest.mark.asyncio
async def test_create_patient_success(client: AsyncClient) -> None:
    patient_in = {
        "patient_id": "P_SUCCESS",
        "name": "홍길동",
        "gender": "M",
        "birth_date": "1975-03-01",
    }
    response = await client.post("/api/v1/patients/", json=patient_in)
    assert response.status_code == status.HTTP_201_CREATED
    data = PatientResponse.model_validate(response.json())
    assert data.patient_id == "P_SUCCESS"


@pytest.mark.asyncio
async def test_create_patient_invalid_gender(client: AsyncClient) -> None:
    # M/F가 아닌 값 입력
    patient_in = {
        "patient_id": "P_INVALID_GENDER",
        "name": "익명",
        "gender": "X",
        "birth_date": "2000-01-01",
    }
    response = await client.post("/api/v1/patients/", json=patient_in)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_update_patient_not_found(client: AsyncClient) -> None:
    update_data = {
        "name": "존재하지 않음",
        "gender": "F",
        "birth_date": "1990-01-01",
        "version": 1,
    }
    response = await client.put("/api/v1/patients/NON_EXISTENT", json=update_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_update_patient_optimistic_lock_e2e(client: AsyncClient) -> None:
    patient_id = "P_LOCK_TEST"
    patient_in = {
        "patient_id": patient_id,
        "name": "최초",
        "gender": "M",
        "birth_date": "1980-01-01",
    }
    await client.post("/api/v1/patients/", json=patient_in)

    # 1. 정상 수정
    update_data = {
        "name": "수정1",
        "gender": "M",
        "birth_date": "1980-01-01",
        "version": 1,
    }
    resp1 = await client.put(f"/api/v1/patients/{patient_id}", json=update_data)
    assert resp1.status_code == status.HTTP_200_OK
    assert resp1.json()["version"] == 2

    # 2. 충돌 (이전 버전 1로 요청)
    resp2 = await client.put(f"/api/v1/patients/{patient_id}", json=update_data)
    assert resp2.status_code == status.HTTP_409_CONFLICT
