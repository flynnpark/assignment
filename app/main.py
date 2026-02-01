from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()


def configure_routes(app: FastAPI) -> None:
    app.include_router(api_router, prefix=settings.api_v1_str)

    @app.get("/")
    def read_root() -> dict[str, str]:
        return {"message": "Hello World from Layered Architecture"}


app = FastAPI(title=settings.project_name)
configure_routes(app)
