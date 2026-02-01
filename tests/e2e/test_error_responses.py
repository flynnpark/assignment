import pytest
from fastapi import FastAPI, status
from httpx import ASGITransport, AsyncClient


@pytest.mark.asyncio
async def test_error_response_format_404(client: AsyncClient) -> None:
    response = await client.get("/api/v1/patients/NON_EXISTENT")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    data = response.json()
    assert "detail" in data
    assert "찾을 수 없습니다" in data["detail"]


@pytest.mark.asyncio
async def test_error_response_format_401(app: FastAPI) -> None:
    # client 피스처를 사용하지 않고 헤더가 없는 클라이언트 생성
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/patients/P1")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "detail" in data
        assert "인증" in data["detail"]


@pytest.mark.asyncio
async def test_error_response_format_409(client: AsyncClient) -> None:
    # 환자 생성
    pid = "ERR_P1"
    await client.post(
        "/api/v1/patients/",
        json={"patient_id": pid, "name": "테스트", "gender": "M", "birth_date": "1990-01-01"},
    )

    # 버전 충돌 유도
    update_data = {
        "name": "수정",
        "gender": "M",
        "birth_date": "1990-01-01",
        "version": 0,  # 잘못된 버전
    }
    response = await client.put(f"/api/v1/patients/{pid}", json=update_data)
    assert response.status_code == status.HTTP_409_CONFLICT
    data = response.json()
    assert "detail" in data
    assert "버전" in data["detail"]
