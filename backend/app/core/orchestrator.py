"""
Full pipeline: classifier → SLMs → fusion by big-LLM.

The fusion prompt is rendered by Jinja2:
    * guidelines_<lang>.txt      → text block
    * fusion_template_<lang>.j2  → layout with placeholders

Support for multiple languages is handled by the `lang` argument
(default "it").  All category descriptions are stored per-language.
"""

import os, torch, yaml
from pathlib import Path
from typing import List, Dict, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
from unsloth import FastLanguageModel
from unsloth.chat_templates import get_chat_template
from .classification import predict
from .slm import run_slm
from ..config import settings

# ────────────────────────────────────────────────────────────────────────────
ROOT       = Path(__file__).resolve().parents[1]   # .../app
DATA_DIR   = ROOT / "data"
PROMPT_DIR = ROOT / "prompts"

with open(DATA_DIR / "medical_specialties.yaml") as f:
    SPECIALTIES = yaml.safe_load(f)

with open(DATA_DIR / "classifiers.yaml") as f:
    CLASSIFIERS = yaml.safe_load(f)

with open(DATA_DIR / "orchestrators.yaml") as f:
    ORCHESTRATORS = yaml.safe_load(f)

# Jinja environment
env = Environment(
    loader=FileSystemLoader(str(PROMPT_DIR)),
    autoescape=False,
)

# Cache for heavy models
_ORCH_CACHE: Dict[str, tuple] = {}

# ────────────────────────────────────────────────────────────────────────────
def _load_orchestrator(orch_id: str):
    """Return (model, tokenizer, chat_tokenizer) – cached."""
    if orch_id in _ORCH_CACHE:
        return _ORCH_CACHE[orch_id]

    cfg = ORCHESTRATORS[orch_id]
    model, tok = FastLanguageModel.from_pretrained(
        cfg["repo"],
        max_seq_length=cfg.get("max_seq_length", 2048),
        dtype=None,
        load_in_4bit=(cfg.get("quant") == "4bit"),
        token=settings.hf_token,
    )
    chat_tok = get_chat_template(tok, chat_template=cfg["chat_template"])
    chat_tok.pad_token = chat_tok.pad_token or "<pad>"
    chat_tok.pad_token_id = chat_tok.pad_token_id or tok.eos_token_id

    FastLanguageModel.for_inference(model)
    _ORCH_CACHE[orch_id] = (model, tok, chat_tok)
    return _ORCH_CACHE[orch_id]

# ────────────────────────────────────────────────────────────────────────────
def pipeline(
    question: str,
    classifier_id: Optional[str] = "distilbert_FL_top2",
    *,
    force_categories: Optional[List[str]] = None,
    orchestrator_id: Optional[str] = None,
    lang: str = "it",
):
    """
    End-to-end inference.  Set `lang` to choose prompt language
    (template + guidelines + category descriptions).
    """
    # 0️⃣  Load orchestrator & prompt files
    orch_id = orchestrator_id or settings.default_orchestrator
    model9b, _, chat_tok = _load_orchestrator(orch_id)

    guidelines_file = PROMPT_DIR / f"{lang}/guidelines.txt"
    template_file   = f"{lang}/fusion_template.j2"
    template = env.get_template(template_file)
    guidelines = (guidelines_file.read_text().strip()
                  if guidelines_file.exists()
                  else "")
    template  = env.get_template(template_file)

    # 1️⃣  Category selection
    if force_categories:
        selected = force_categories
        weights  = {c: 1.0 for c in selected}
    elif classifier_id:
        cfg = CLASSIFIERS[classifier_id]
        pred = predict(question, cfg, force_one_class=True)
        mask = pred["pred_binary"][0]
        selected = [
            name for name, info in SPECIALTIES.items()
            if mask[info["id"]] == 1
        ]
        weights = {
            name: float(pred["probs"][0, SPECIALTIES[name]["id"]])
            for name in selected
        }
    else:
        raise ValueError("Need `force_categories` or `classifier_id`")

    # 2️⃣  Run SLMs
    answers: Dict[str, str] = {}
    for cat in selected:
        answers[cat] = run_slm(question, SPECIALTIES[cat], lang=lang)

    # Build answers_block (can be re-templated by editing .j2 file)
    answers_block = "\n\n".join(
        f"Expert opinion in {SPECIALTIES[cat]['description'].get(lang, SPECIALTIES[cat]['description']['en'])} "
        f"(weight: {weights[cat]:.3f}): {answers[cat]}"
        for cat in selected
    )

    # 3️⃣  Render fusion prompt with Jinja
    fusion_prompt = template.render(
        guidelines   = guidelines,
        question     = question,
        answers_block= answers_block,
    )

    # 4️⃣  Generate final answer
    msgs = [{"role": "user", "content": fusion_prompt}]
    in_ids = chat_tok.apply_chat_template(
        msgs, tokenize=True, add_generation_prompt=True, return_tensors="pt"
    ).to("cuda")
    attn_mask = (in_ids != chat_tok.pad_token_id).int()

    out = model9b.generate(
        input_ids=in_ids,
        attention_mask=attn_mask,
        max_new_tokens=1024,
        use_cache=True,
        pad_token_id=chat_tok.eos_token_id,
    )
    gen_start = in_ids.shape[1]
    final_answer = chat_tok.batch_decode(
        out[:, gen_start:], skip_special_tokens=True
    )[0]

    return {
        "categories": [SPECIALTIES[c]["label_en"] for c in selected],
        "slm_answers": answers,
        "final_answer": final_answer,
        "probabilities": {
            SPECIALTIES[c]["label_en"]: weights[c] for c in selected
        },
    }
