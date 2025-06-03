"""
Utilities to reformulate a multi-turn conversation into a single, well-formed
question **using the very same orchestrator model** that will later perform
the answer fusion.
"""

from __future__ import annotations
from typing import List
import torch
from pydantic import BaseModel
from .orchestrator import _load_orchestrator   # shared cache

# ──────────────────────────────────────────────────────────────
# Public Pydantic model (also used by the API layer)
# ──────────────────────────────────────────────────────────────

class Turn(BaseModel):
    """A single chat turn."""
    role: str            # "user" | "assistant"
    content: str

# ──────────────────────────────────────────────────────────────
# Helper functions
# ──────────────────────────────────────────────────────────────

MAX_REFORM_TOKENS = 3_000
REFORM_STATIC = (
    "Sei un assistente che riformula una conversazione medica.\n"
    "Riformula l’ultima richiesta del paziente in modo completo e coerente, "
    "mantenendo tutti i dettagli clinici rilevanti. Scrivi nella stessa lingua "
    "del paziente.\n\n"
)

def _count_tokens(tokenizer, text: str) -> int:
    """Return token count for the given tokenizer."""
    return len(tokenizer(text).input_ids)

def trim_for_reform(thread: List[Turn], tokenizer) -> List[Turn]:
    """
    Keep **first** and **last** turn, then drop the oldest middle turns until
    the prompt length fits within `MAX_REFORM_TOKENS`.
    """
    trimmed = thread.copy()
    while (
        _count_tokens(
            tokenizer,
            REFORM_STATIC +
            "\n".join(
                f"{'Paziente' if t.role == 'user' else 'AI'}: {t.content}"
                for t in trimmed
            ) +
            "\n\nDomanda sintetizzata:"
        ) > MAX_REFORM_TOKENS and len(trimmed) > 2
    ):
        trimmed.pop(1)                               # drop 2nd (oldest-middle)
    return trimmed

def reformulate_history(thread: List[Turn], orchestrator_id: str) -> str:
    """
    Use the orchestrator *itself* to generate a single-sentence question
    from the trimmed history.
    """
    model, tok, _ = _load_orchestrator(orchestrator_id)
    device = next(model.parameters()).device

    # Build the final prompt
    history_txt = "\n".join(
        f"{'Paziente' if t.role == 'user' else 'AI'}: {t.content}"
        for t in thread
    )
    prompt = REFORM_STATIC + history_txt + "\n\nDomanda sintetizzata:"

    inputs = tok(prompt, return_tensors="pt").to(device)
    with torch.inference_mode():
        out_ids = model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            eos_token_id=tok.eos_token_id,
            pad_token_id=tok.pad_token_id,
        )

    full = tok.decode(out_ids[0], skip_special_tokens=True)
    # Strip the prompt part → keep only the generated reformulation
    return full[len(prompt):].strip()
