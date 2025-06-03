"""
Utilities for a multi-label classifier (DistilBERT by default).

The YAML config must expose:
    path:        HF checkpoint or local folder
    mode:        "threshold" | "top"
    threshold:   float   (if mode == "threshold")
    n:           int     (if mode == "top")
"""

import numpy as np
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
)

# --------------------------------------------------------------------------- #
def _load_classifier(path: str):
    """Load model + tokenizer once per call (or cache externally)."""
    model = AutoModelForSequenceClassification.from_pretrained(path)
    tokenizer = AutoTokenizer.from_pretrained(path)
    return model, tokenizer

def predict(
    text: str,
    cfg: dict,
    *,
    force_one_class: bool = True,
):
    """Return logits, probs and a 0/1 mask of selected classes."""
    model, tok = _load_classifier(cfg["path"])

    trainer = Trainer(
        model=model,
        args=TrainingArguments(report_to="none", output_dir="/tmp"),
    )

    enc = tok(text, truncation=True, padding="max_length", max_length=512)
    ds = Dataset.from_dict({
        "input_ids": [enc["input_ids"]],
        "attention_mask": [enc["attention_mask"]],
    })
    logits = trainer.predict(ds).predictions
    probs  = 1 / (1 + np.exp(-logits))          # sigmoid

    if cfg["mode"] == "threshold":
        binary = (probs >= cfg["threshold"]).astype(int)
        if force_one_class and binary.sum() == 0:
            binary[0, np.argmax(probs)] = 1
    else:                                       # "top"
        n = cfg["n"]
        binary = np.zeros_like(probs, dtype=int)
        top_idx = np.argsort(probs[0])[-n:]
        binary[0, top_idx] = 1
        if force_one_class and binary.sum() == 0:
            binary[0, np.argmax(probs)] = 1

    return {"logits": logits, "probs": probs, "pred_binary": binary}
