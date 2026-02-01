from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from app.api.v1.router import configure_router
from app.core.config import get_settings
from app.core.container import AppProvider
from app.core.exceptions import configure_exceptions
from app.db.base_class import Base

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    # 앱 시작 시 테이블 생성
    container: AsyncContainer = app.state.dishka_container
    engine = await container.get(AsyncEngine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # 앱 종료 시 처리 로직 (필요 시)


def create_app(container: AsyncContainer | None = None) -> FastAPI:
    app = FastAPI(
        title=settings.project_name,
        description="Aitrics 채용 과제: 환자 생체 신호 모니터링 및 위험도 분석 시스템",
        version="0.1.0",
        lifespan=lifespan,
    )

    # 1. 전역 설정 연동
    configure_exceptions(app)
    configure_router(app)

    # 2. DI 설정
    if container is None:
        container = make_async_container(AppProvider())

    setup_dishka(container, app)

    return app


app = create_app()
