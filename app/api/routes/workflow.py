from fastapi import APIRouter, HTTPException, status

from app.models.workflow_models import WorkflowRequest, WorkflowResponse
from app.workflow.graph import compile_workflow

router = APIRouter()


@router.post("/workflow", response_model=WorkflowResponse)
def workflow(request: WorkflowRequest) -> WorkflowResponse:
    try:
        graph = compile_workflow()
        result = graph.invoke({"topic": request.topic})
    except Exception as exc:
        raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Workflow execution failed.",
    ) from exc
    return WorkflowResponse(
        plan=result.get("plan", {}),
        research=result.get("research", {}),
        markdown=result.get("markdown", ""),
    )
