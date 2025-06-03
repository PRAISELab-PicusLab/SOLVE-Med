"""
Main endpoint that covers *full* pipeline (classification + SLM + orchestrator).
"""
from fastapi import APIRouter, Query
from ..schemas import Question, AnswerResponse
from ...core.orchestrator import pipeline

router = APIRouter()

@router.post(
    "/answer",
    response_model=AnswerResponse,
    summary="Full pipeline answer (multi-SLM + orchestrator)",
)
def answer(
    question: Question,
    orchestrator: str | None = Query(
        default=None,
        description="Orchestrator ID (see orchestrators.yaml) – optional",
    )
):
    return pipeline(question.text, orchestrator_id=orchestrator)
