import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.patient import PatientResponse


@pytest.mark.asyncio
async def test_create_and_get_patient_e2e(client: AsyncClient) -> None:
    # 1. 환자 생성
    patient_in = {
        "patient_id": "E2E_P001",
        "name": "E2E 환자",
        "gender": "M",
        "birth_date": "1990-01-01",
    }
    create_resp = await client.post("/api/v1/patients/", json=patient_in)
    assert create_resp.status_code == status.HTTP_201_CREATED

    # 2. 응답 DTO(Schema) 활용 검증
    created_patient = PatientResponse.model_validate(create_resp.json())
    assert created_patient.patient_id == patient_in["patient_id"]
    assert created_patient.version == 1

    # 3. 환자 조회
    get_resp = await client.get(f"/api/v1/patients/{patient_in['patient_id']}")
    assert get_resp.status_code == status.HTTP_200_OK
    fetched_patient = PatientResponse.model_validate(get_resp.json())
    assert fetched_patient.name == patient_in["name"]


@pytest.mark.asyncio
async def test_update_patient_optimistic_lock_e2e(client: AsyncClient) -> None:
    patient_id = "E2E_P002"
    patient_in = {
        "patient_id": patient_id,
        "name": "최초 이름",
        "gender": "F",
        "birth_date": "1985-12-12",
    }
    await client.post("/api/v1/patients/", json=patient_in)

    # 정상 수정 (v1 -> v2)
    update_data = {
        "name": "수정된 이름",
        "gender": "F",
        "birth_date": "1985-12-12",
        "version": 1,
    }
    update_resp = await client.put(f"/api/v1/patients/{patient_id}", json=update_data)
    assert update_resp.status_code == status.HTTP_200_OK

    # 버전 충돌 (다시 v1으로 수정 시도)
    conflict_resp = await client.put(f"/api/v1/patients/{patient_id}", json=update_data)
    assert conflict_resp.status_code == status.HTTP_409_CONFLICT
