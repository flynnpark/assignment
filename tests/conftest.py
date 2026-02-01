from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from dishka import AsyncContainer, Scope, make_async_container, provide
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from app.core.config import Settings, get_settings
from app.core.container import AppProvider
from app.db.base_class import Base
from app.main import create_app
from tests.factories import TestDataFactory


class TestProvider(AppProvider):
    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        settings = get_settings()
        settings.database_url = "sqlite+aiosqlite:///:memory:"
        return settings

    @provide(scope=Scope.APP)
    def get_engine(self, settings: Settings) -> AsyncEngine:
        return create_async_engine(settings.database_url, connect_args={"check_same_thread": False})


@pytest_asyncio.fixture(scope="session")
async def test_container() -> AsyncGenerator[AsyncContainer]:
    container = make_async_container(TestProvider())

    engine = await container.get(AsyncEngine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield container
    await container.close()


@pytest_asyncio.fixture
async def app(test_container: AsyncContainer) -> FastAPI:
    return create_app(container=test_container)


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient]:
    # 기본적으로 유효한 토큰을 헤더에 포함
    headers = {"Authorization": "Bearer valid-token"}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=headers) as ac:
        yield ac


@pytest_asyncio.fixture
async def db_session(test_container: AsyncContainer) -> AsyncGenerator[AsyncSession]:
    async with test_container() as request_container:
        session = await request_container.get(AsyncSession)
        yield session
        await session.rollback()


@pytest.fixture
def factory() -> type[TestDataFactory]:
    return TestDataFactory
