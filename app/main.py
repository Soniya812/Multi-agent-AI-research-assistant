from fastapi import FastAPI

from app.api.routes.chat import router as chat_router
from app.api.routes.health import router as health_router
from app.api.routes.planner import router as planner_router
from app.api.routes.research import router as research_router
from app.api.routes.writer import router as writer_router
from app.api.routes.workflow import router as workflow_router
from app.core.config import settings
from app.core.logging import logger

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(planner_router)
app.include_router(research_router)
app.include_router(writer_router)
app.include_router(workflow_router)


@app.get("/")
def read_root() -> dict[str, str]:
    logger.info("Root endpoint called")
    return {"message": "Multi-Agent AI Research Assistant API"}
