from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    response: str = Field(..., description="LLM response content")
    provider: str = Field(..., description="Configured LLM provider")
