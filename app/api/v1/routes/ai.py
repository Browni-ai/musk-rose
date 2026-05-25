from fastapi import APIRouter, HTTPException

from app.models.schemas import AiFollowupRequest
from app.repositories.session_repo import SessionNotFoundError
from app.services.ai_service import AiServiceError, generate_followup
from app.services.session_service import session_service

router = APIRouter(prefix="/sessions", tags=["ai"])


@router.post("/{code}/ai/{idx}")
async def create_ai_followup(code: str, idx: int, body: AiFollowupRequest) -> dict:
    try:
        await session_service.get(code)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found") from None

    try:
        text = await generate_followup(
            question=body.question,
            answer_a=body.answerA,
            answer_b=body.answerB,
            name_a=body.nameA,
            name_b=body.nameB,
        )
    except AiServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if text:
        await session_service.set_ai(code, idx, text)

    return {"aiQuestion": text}
