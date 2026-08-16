from typing import List

from pydantic import BaseModel, Field


class WriterInput(BaseModel):
    title: str = Field(..., description="Report title")
    summary: str = Field(..., description="Research summary content")
    key_concepts: List[str] = Field(..., description="Key concepts list")
    important_points: List[str] = Field(..., description="Important points list")
    conclusion: str = Field(..., description="Research conclusion")


class WriterResponse(BaseModel):
    markdown: str = Field(..., description="Generated research report in Markdown")
