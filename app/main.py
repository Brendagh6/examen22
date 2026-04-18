from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import Response

from app.api.routes import auth_router, categories_router, courses_router, health_router
from app.core.config import settings
from app.core.errors import http_error_handler, validation_exception_handler
from app.db.base import Base
from app.db.session import engine
import app.models  # noqa: F401


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, http_error_handler)

    @app.on_event("startup")
    def _startup() -> None:
        Base.metadata.create_all(bind=engine)

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(categories_router)
    app.include_router(courses_router)
    @app.get("/", include_in_schema=False)
    def root() -> JSONResponse:
        return JSONResponse({"message": "API Examen Técnico Backend 2"})

    return app


app = create_app()

