from fastapi import APIRouter, HTTPException, status

from app.agents.research_agent import ResearchAgent, ResearchAgentError
from app.models.research_models import ResearchRequest, ResearchResponse

router = APIRouter()


@router.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest) -> ResearchResponse:
    agent = ResearchAgent()
    try:
        result = agent.research(request.topic)
    except ResearchAgentError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    return ResearchResponse(**result)
