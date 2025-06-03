"""
Small-Language-Model helper.
If settings.load_strategy == 'full_mem' we keep each SLM in RAM.
Otherwise we free GPU memory after every call.
"""

import gc, torch
from typing import Dict, Tuple
from unsloth import FastLanguageModel
from ..config import settings

# Cache for "full_mem" mode
_SLM_CACHE: Dict[str, Tuple[object, object]] = {}

_ALPACA_TEMPLATE = (
    "Below is an instruction that describes a task, paired with an input that "
    "provides further context. Write a response that appropriately completes "
    "the request.\n\n### Instruction:\n{instruction}\n\n### Input:\n{input}\n\n"
    "### Response:\n"
)

def _load_slm(path: str, *, max_seq_length: int = 2048):
    if settings.load_strategy == "full_mem" and path in _SLM_CACHE:
        return _SLM_CACHE[path]

    model, tok = FastLanguageModel.from_pretrained(
        model_name=path,
        max_seq_length=max_seq_length,
        dtype=None,
        load_in_4bit=True,
    )
    if settings.load_strategy == "full_mem":
        _SLM_CACHE[path] = (model, tok)
    return model, tok

def run_slm(
    question: str,
    info: dict,
    *,
    lang: str = "it",
    max_seq_length: int = 2048,
) -> str:
    """
    Generate an answer for `question` with the SLM specified in `info`.
    `info` must contain:
        slm_path
        description (dict with language keys, at least 'en')
    """
    model, tok = _load_slm(info["slm_path"], max_seq_length=max_seq_length)
    FastLanguageModel.for_inference(model)

    desc_en = info["description"]["en"]
    instruction = (
        f"You are a doctor specializing in '{desc_en}'. "
        "Answer the patient's questions."
    )
    prompt = _ALPACA_TEMPLATE.format(instruction=instruction, input=question)
    inputs = tok([prompt], return_tensors="pt").to("cuda")

    out = model.generate(**inputs, max_new_tokens=256, use_cache=True)
    decoded = tok.decode(out[0], skip_special_tokens=True)
    answer = decoded.split("### Response:\n", 1)[-1].strip()

    if settings.load_strategy == "low_mem":
        del model, tok, inputs, out
        torch.cuda.empty_cache(); gc.collect()

    return answer
