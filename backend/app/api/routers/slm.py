"""
Endpoint that forces a *single* SLM – useful for debugging or UI “accordion”.
"""
from fastapi import APIRouter, HTTPException, Path, Query
from ..schemas import Question, AnswerResponse
from ...core.orchestrator import pipeline, SPECIALTIES

router = APIRouter()

@router.post(
    "/answer_slm/{category}",
    response_model=AnswerResponse,
    summary="Answer using exactly one SLM (no 9B fusion)",
)
def answer_single_slm(
    category: str = Path(..., description="Internal category name"),
    question: Question = ...,
    orchestrator: str | None = Query(None),
):
    if category not in SPECIALTIES:
        raise HTTPException(404, f"Unknown category: {category}")

    result = pipeline(
        question.text,
        classifier_id=None,
        force_categories=[category],
        orchestrator_id=orchestrator,
    )
    # Keep schema identical, but final_answer equals the SLM answer
    return AnswerResponse(
        categories   = [result["categories"][0]],
        slm_answers  = {category: result["slm_answers"][category]},
        final_answer = result["slm_answers"][category],
        probabilities= None,
    )
