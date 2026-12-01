from typing import Literal

from fastapi import APIRouter, Query, Depends
from fastapi_restful.cbv import cbv
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.answer import AskResponse
from app.services.answer_service import AnswerService

answer_router = APIRouter(prefix="/answer", tags=["answer"])

@cbv(answer_router)
class AnswerRouter:
    def __init__(self):
        self.answer_service = AnswerService()

    @answer_router.post("/", response_model=AskResponse)
    def ask_equipment_question(
        self,
        question: str = Query(
            ...,
            min_length=3,
            max_length=1000,
        ),
        equipment_id: int | None = Query(
            default=None,
            gt=0,
        ),
        provider: Literal["openai", "qwen", "claude"]  = "openai",
        db: Session = Depends(get_db)
    ):
        return self.answer_service.generate_answer(
            db=db,
            question=question.strip(),
            equipment_id=equipment_id,
            provider=provider,
        )