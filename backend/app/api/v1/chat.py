
from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter

from app.core.limiter import limiter
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import generate_chat_response


router = APIRouter(
    prefix="/chat",
    tags=["Solo AI"],
)


@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
)
@limiter.limit("10/minute")
async def chat_with_solo_ai(
    request: Request,
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        reply = await generate_chat_response(payload)

        return ChatResponse(
            reply=reply,
            model="Qwen2.5-1.5B-Instruct-GGUF",
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Solo AI is currently unavailable. "
                "Please ensure the local model server is running."
            ),
        )
