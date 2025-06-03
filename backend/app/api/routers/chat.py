"""
/chat/answer  – Multi-turn chat endpoint.

Steps
-----
1. Trim history so the reformulation prompt stays short.
2. Reformulate using the **same** orchestrator chosen by the caller
   (or the default one from settings).
3. Run the full pipeline (classifier → SLMs → fusion).
"""

from __future__ import annotations
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ...core.reform import Turn, trim_for_reform, reformulate_history
from ...core.orchestrator import pipeline, _load_orchestrator
from ...config import settings

router = APIRouter(prefix="/chat")

# ──────────────────────────────────────────────────────────────
# Request / response models
# ──────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    thread: List[Turn]

class ChatResponse(BaseModel):
    final_answer: str
    expert_cards: Dict[str, str] | None = None   # SLM answers
    reform_q: str                                # reformulated question
    categories: List[str] | None = None          # public category labels
    probabilities: Dict[str, float] | None = None

# ──────────────────────────────────────────────────────────────
# Endpoint
# ──────────────────────────────────────────────────────────────

@router.post("/answer", response_model=ChatResponse)
def chat_answer(
    req: ChatRequest,
    orchestrator: Optional[str] = Query(
        default=None,
        description="Optional orchestrator override (ID from orchestrators.yaml)",
    ),
):
    # Basic validation
    if not req.thread or req.thread[-1].role != "user":
        raise HTTPException(400, "Last turn must be role='user'.")

    orch_id = orchestrator or settings.default_orchestrator

    # 1️⃣  Trim history
    _, tok_tmp, _ = _load_orchestrator(orch_id)
    trimmed = trim_for_reform(req.thread, tok_tmp)

    # 2️⃣  Reformulate
    reform_q = reformulate_history(trimmed, orch_id)

    # 3️⃣  Full pipeline (classification, SLMs, fusion)
    result = pipeline(
        reform_q,
        orchestrator_id=orch_id,
        classifier_id="distilbert_FL_top2",   # ← your default classifier
        lang="it",
    )

    # 4️⃣  Build response
    return ChatResponse(
        final_answer  = result["final_answer"],
        expert_cards  = result["slm_answers"],
        reform_q      = reform_q,
        categories    = result["categories"],
        probabilities = result["probabilities"],
    )
