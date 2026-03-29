from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.schemas.llm import GenerateRequest, GenerateResponse
from app.services.llm_service import generate_text

router = APIRouter(prefix="/llm", tags=["llm"])


@router.post("/generate", response_model=GenerateResponse)
async def generate(payload: GenerateRequest) -> GenerateResponse:
    if not payload.prompt.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="empty_prompt")
    return GenerateResponse(text=generate_text(payload.prompt))
