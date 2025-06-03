#!/usr/bin/env python
"""
Train a multilabel classifier (Router Agent) for SOLVE-Med.
Run:
    python training/scripts/train_classifier.py --cfg training/scripts/cfg/distilbert_multilingual.yaml
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import torch
import yaml
from sklearn.metrics import fbeta_score
from transformers import (
    AutoConfig,
    AutoModelForSequenceClassification,
    AutoTokenizer,
    EarlyStoppingCallback,
    Trainer,
    TrainingArguments,
)

from data_utils import load_dataset_as_hf


# --------------------------------------------------------------------- #
#  Weighted focal-loss definition                                       #
# --------------------------------------------------------------------- #
class WeightedFocalLoss(torch.nn.Module):
    def __init__(self, alpha: float = 0.25, gamma: float = 2.0):
        super().__init__()
        self.alpha, self.gamma = alpha, gamma

    def forward(self, logits, labels):  # shape: (B, C)
        bce = torch.nn.functional.binary_cross_entropy_with_logits(
            logits, labels, reduction="none"
        )
        probs = torch.sigmoid(logits)
        pt = torch.where(labels == 1, probs, 1 - probs)
        loss = self.alpha * (1 - pt) ** self.gamma * bce
        return loss.mean()


class CustomTrainer(Trainer):
    def __init__(self, focal_loss: WeightedFocalLoss, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.focal_loss = focal_loss

    def compute_loss(self, model, inputs, return_outputs=False):
        labels = inputs.pop("labels").float()
        outputs = model(**inputs)
        loss = self.focal_loss(outputs.logits, labels)
        return (loss, outputs) if return_outputs else loss


# --------------------------------------------------------------------- #
#  Metrics                                                              #
# --------------------------------------------------------------------- #
def compute_metrics(eval_pred: Tuple[np.ndarray, np.ndarray]) -> Dict[str, float]:
    logits, labels = eval_pred
    probs = 1 / (1 + np.exp(-logits))
    thr = 0.5
    preds = (probs >= thr).astype(int)

    # force at least one positive
    for i in range(preds.shape[0]):
        if preds[i].sum() == 0:
            preds[i, np.argmax(probs[i])] = 1

    f2 = fbeta_score(labels, preds, beta=2, average="macro", zero_division=0)
    return {"f2_macro": f2}


# --------------------------------------------------------------------- #
#  Main                                                                 #
# --------------------------------------------------------------------- #
def main(cfg_path: Path, data_root_override: str | None):
    cfg = yaml.safe_load(open(cfg_path))

    # ----------------------------------------------------------------- #
    #  1. Data paths & label mapping                                    #
    # ----------------------------------------------------------------- #
    data_cfg = cfg["data"]
    root_dir = Path(data_root_override) if data_root_override else Path(data_cfg["root_dir"])

    train_csv = root_dir / data_cfg["train_csv"]
    val_csv   = root_dir / data_cfg["val_csv"]

    # build label mapping from train split
    train_df = load_dataset_as_hf.__globals__["pd"].read_csv(train_csv)
    classes  = sorted(train_df[data_cfg["label_column"]].unique().tolist())
    label2id = {c: i for i, c in enumerate(classes)}
    id2label = {v: k for k, v in label2id.items()}

    # save mapping for inference time
    (Path(cfg["training"]["output_dir"]).mkdir(parents=True, exist_ok=True))
    with open(Path(cfg["training"]["output_dir"]) / "label_mapping.json", "w") as f:
        json.dump({"label2id": label2id, "id2label": id2label}, f, indent=2)

    # ----------------------------------------------------------------- #
    #  2. Tokenizer & datasets                                          #
    # ----------------------------------------------------------------- #
    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name"])
    tokenizer.model_max_length = 512

    train_ds = load_dataset_as_hf(
        train_csv,
        data_cfg["text_column"],
        data_cfg["label_column"],
        label2id,
        tokenizer,
    )
    val_ds = load_dataset_as_hf(
        val_csv,
        data_cfg["text_column"],
        data_cfg["label_column"],
        label2id,
        tokenizer,
    )

    # ----------------------------------------------------------------- #
    #  3. Model                                                         #
    # ----------------------------------------------------------------- #
    hparams = cfg["training"]
    model_cfg = AutoConfig.from_pretrained(
        cfg["model_name"],
        num_labels=cfg["num_labels"],
        problem_type="multi_label_classification",
    )
    model = AutoModelForSequenceClassification.from_pretrained(
        cfg["model_name"], config=model_cfg
    )

    focal = WeightedFocalLoss(alpha=hparams["alpha"], gamma=hparams["gamma"])

    # ----------------------------------------------------------------- #
    #  4. Trainer                                                       #
    # ----------------------------------------------------------------- #
    t_args = TrainingArguments(
        output_dir           = hparams["output_dir"],
        learning_rate        = hparams["learning_rate"],
        weight_decay         = hparams["weight_decay"],
        per_device_train_batch_size = hparams["batch_size"],
        per_device_eval_batch_size  = hparams["batch_size"],
        gradient_accumulation_steps = hparams["gradient_accum_steps"],
        num_train_epochs     = hparams["num_epochs"],
        lr_scheduler_type    = hparams["lr_scheduler"],
        fp16                 = not torch.cuda.is_bf16_supported(),
        bf16                 = torch.cuda.is_bf16_supported(),
        evaluation_strategy  = "epoch",
        save_strategy        = "epoch",
        load_best_model_at_end = True,
        metric_for_best_model  = "f2_macro",
        greater_is_better      = True,
        seed                   = hparams["seed"],
        report_to              = "none",
    )

    trainer = CustomTrainer(
        focal_loss   = focal,
        model        = model,
        args         = t_args,
        train_dataset= train_ds,
        eval_dataset = val_ds,
        tokenizer    = tokenizer,
        compute_metrics = compute_metrics,
        callbacks    = [EarlyStoppingCallback(early_stopping_patience=3)],
    )

    # ----------------------------------------------------------------- #
    #  5. Train                                                         #
    # ----------------------------------------------------------------- #
    trainer.train()
    trainer.save_model(hparams["output_dir"])
    tokenizer.save_pretrained(hparams["output_dir"])
    print("\n✅ Training complete – best model saved to", hparams["output_dir"])


# --------------------------------------------------------------------- #
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cfg", required=True, help="YAML config file")
    parser.add_argument("--data.root_dir", dest="data_root", help="Optional dataset dir override")
    args = parser.parse_args()

    main(Path(args.cfg), args.data_root)
