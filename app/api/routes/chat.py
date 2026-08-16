from fastapi import APIRouter, HTTPException, status

from app.models.request_models import ChatRequest
from app.models.response_models import ChatResponse
from app.services.llm import LLMService, LLMServiceError

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    service = LLMService()
    try:
        response_text = service.generate_response(request.message)
    except LLMServiceError as exc:
        # Map internal LLM errors to a 502 Bad Gateway for clients
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    return ChatResponse(response=response_text, provider=service.provider)
