from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.container import AppProvider

settings = get_settings()


def create_app(container: AsyncContainer | None = None) -> FastAPI:
    app = FastAPI(title=settings.project_name)
    app.include_router(api_router, prefix=settings.api_v1_str)

    @app.get("/")
    def read_root() -> dict[str, str]:
        return {"message": "Hello World from Layered Architecture with Dishka"}

    # Container setup
    if container is None:
        container = make_async_container(AppProvider())

    setup_dishka(container, app)

    return app


app = create_app()
