from fastapi import APIRouter, HTTPException, status

from app.agents.writer_agent import WriterAgent, WriterAgentError
from app.models.writer_models import WriterInput, WriterResponse

router = APIRouter()


@router.post("/writer", response_model=WriterResponse)
def writer(request: WriterInput) -> WriterResponse:
    agent = WriterAgent()
    try:
        markdown = agent.write(request.dict())
    except WriterAgentError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    return WriterResponse(markdown=markdown)
