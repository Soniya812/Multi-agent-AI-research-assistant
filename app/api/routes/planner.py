from fastapi import APIRouter, HTTPException, status

from app.agents.planner_agent import PlannerAgent, PlannerAgentError
from app.models.planner_models import PlannerRequest, PlannerResponse

router = APIRouter()


@router.post("/planner", response_model=PlannerResponse)
def planner(request: PlannerRequest) -> PlannerResponse:
    agent = PlannerAgent()
    try:
        plan = agent.create_plan(request.topic)
    except PlannerAgentError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    return PlannerResponse(**plan)
