from app.models.planner_models import PlannerResponse
from app.models.research_models import ResearchResponse
from app.models.writer_models import WriterResponse
from pydantic import BaseModel, Field


class WorkflowRequest(BaseModel):
    topic: str = Field(..., min_length=3, description="Research topic for the LangGraph workflow")


class WorkflowResponse(BaseModel):
    plan: PlannerResponse = Field(..., description="Structured research plan from the Planner agent")
    research: ResearchResponse = Field(..., description="Structured research summary from the Research agent")
    markdown: str = Field(..., description="Generated research report in Markdown from the Writer agent")
