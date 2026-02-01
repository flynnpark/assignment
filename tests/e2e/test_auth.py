import pytest
from fastapi import FastAPI, status
from httpx import ASGITransport, AsyncClient


@pytest.mark.asyncio
async def test_auth_missing_header(app: FastAPI) -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/patients/P1")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_auth_invalid_format(client: AsyncClient) -> None:
    # client.get 등에 직접 넘기는 헤더는 병합됩니다.
    response = await client.get("/api/v1/patients/P1", headers={"Authorization": "Basic wrong"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_auth_success_with_bearer(client: AsyncClient) -> None:
    response = await client.get("/api/v1/patients/NON_EXISTENT")
    assert response.status_code == status.HTTP_404_NOT_FOUND
