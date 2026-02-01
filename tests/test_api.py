import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_read_root(client: AsyncClient) -> None:
    response = await client.get("/")
    assert response.status_code == 200
    assert "Hello World" in response.json()["message"]


@pytest.mark.asyncio
async def test_create_patient(client: AsyncClient) -> None:
    patient_data = {
        "patient_id": "P00001234",
        "name": "홍길동",
        "gender": "M",
        "birth_date": "1975-03-01",
    }
    response = await client.post("/api/v1/patients/", json=patient_data)
    assert response.status_code == 201
    data = response.json()
    assert data["patient_id"] == patient_data["patient_id"]
    assert data["name"] == patient_data["name"]
    assert data["version"] == 1
