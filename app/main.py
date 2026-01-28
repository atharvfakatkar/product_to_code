from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.intake import router as intake_router
from .api.workflow import router as workflow_router
from .core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="AI Product-to-Code System - Complete workflow from product request to code generation",
        version="1.0.0"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify actual origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(intake_router)
    app.include_router(workflow_router)

    return app


app = create_app()


