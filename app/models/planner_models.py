from typing import List

from pydantic import BaseModel, Field


class Subtask(BaseModel):
    title: str = Field(..., description="Subtask title")
    description: str = Field(..., description="Subtask description")


class PlannerRequest(BaseModel):
    topic: str = Field(..., min_length=3, description="Research topic to plan for")


class PlannerResponse(BaseModel):
    title: str = Field(..., description="Title of the research plan")
    subtasks: List[Subtask] = Field(..., description="Ordered list of subtasks")
