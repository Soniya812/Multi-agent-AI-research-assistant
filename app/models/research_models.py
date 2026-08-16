from typing import List

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3, description="Research topic to summarize")


class ResearchResponse(BaseModel):
    title: str = Field(..., description="Title of the research summary")
    summary: str = Field(..., description="Detailed research summary")
    key_concepts: List[str] = Field(..., description="List of key concepts")
    important_points: List[str] = Field(..., description="Important points or findings")
    conclusion: str = Field(..., description="Concluding summary")
