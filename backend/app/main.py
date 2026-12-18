"""FastAPI application entry point."""

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.applications import router as applications_router
from app.api.routes.assistant import router as assistant_router
from app.api.routes.cases import router as cases_router
from app.api.routes.preview import router as preview_router
from app.api.routes.workflow import router as workflow_router
from app.database import init_db
from app.memory.geniffy_service import MemoryIntegrationError

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sahayak API",
    description="Synthetic case preparation and continuity for service-centre operators.",
    version="0.1.0",
)
app.include_router(cases_router)
app.include_router(preview_router)
app.include_router(workflow_router)
app.include_router(assistant_router)
app.include_router(applications_router)

init_db()


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is responding."""
    return {"status": "ok"}


@app.exception_handler(MemoryIntegrationError)
async def memory_integration_error(
    request: Request, exc: MemoryIntegrationError
) -> JSONResponse:
    logger.error(
        "Case memory request failed",
        extra={"request_id": exc.request_id, "path": request.url.path},
    )
    return JSONResponse(
        status_code=503,
        content={"detail": exc.detail, "request_id": exc.request_id},
        headers={"X-Request-ID": exc.request_id},
    )


frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
