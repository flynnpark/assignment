from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from app.api.v1.router import configure_router
from app.core.config import get_settings
from app.core.container import AppProvider
from app.core.exceptions import configure_exceptions

settings = get_settings()


def create_app(container: AsyncContainer | None = None) -> FastAPI:
    app = FastAPI(
        title=settings.project_name,
        description="Aitrics 채용 과제: 환자 생체 신호 모니터링 및 위험도 분석 시스템",
        version="0.1.0",
    )

    configure_exceptions(app)
    configure_router(app)

    if container is None:
        container = make_async_container(AppProvider())

    setup_dishka(container, app)

    return app


app = create_app()
