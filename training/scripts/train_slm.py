#!/usr/bin/env python
"""
Fine-tune a Specialist Language Model (SLM) with unsloth + TRL SFTTrainer.

Usage:
    python training/scripts/train_slm.py \
           --cfg training/scripts/cfg/slm_dermatology.yaml
"""

from __future__ import annotations
import argparse, json, random, yaml
from pathlib import Path
from typing import Dict

import numpy as np
import torch
from datasets import Dataset
from transformers import TrainingArguments, EarlyStoppingCallback
from trl import SFTTrainer
from unsloth import FastLanguageModel, is_bfloat16_supported


# --------------------------------------------------------------------- #
#  Helpers                                                              #
# --------------------------------------------------------------------- #
def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def format_dataset(
    df,
    question_col: str,
    answer_col: str,
    prompt_tpl: str,
    eos: str,
) -> Dataset:
    eos_token = eos or ""
    def _map(examples):
        texts = [
            prompt_tpl.format(question=q, answer=a) + eos_token
            for q, a in zip(examples[question_col], examples[answer_col])
        ]
        return {"text": texts}
    ds = Dataset.from_pandas(df[[question_col, answer_col]])
    return ds.map(_map, batched=True)


# --------------------------------------------------------------------- #
#  Main                                                                 #
# --------------------------------------------------------------------- #
def main(cfg_path: Path):
    cfg = yaml.safe_load(open(cfg_path))

    set_seed(cfg["train_args"]["seed"])

    # --------------------- 1. Model ----------------------------------- #
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name       = cfg["base_model"],
        max_seq_length   = 2048,
        dtype            = None,
        load_in_4bit     = True,
        token            = cfg["token"],
    )

    # --------------------- 2. Data ------------------------------------ #
    import pandas as pd

    root = Path(cfg["data"]["root_dir"])
    train_df = pd.read_csv(root / cfg["data"]["train_csv"])
    val_df   = pd.read_csv(root / cfg["data"]["val_csv"])

    prompt_tpl = cfg["prompt"]["template"]
    eos_token  = cfg["prompt"].get("eos") or tokenizer.eos_token

    train_ds = format_dataset(
        train_df,
        cfg["data"]["text_column"],
        cfg["data"]["answer_column"],
        prompt_tpl,
        eos_token,
    )
    val_ds = format_dataset(
        val_df,
        cfg["data"]["text_column"],
        cfg["data"]["answer_column"],
        prompt_tpl,
        eos_token,
    )

    # --------------------- 3. Trainer --------------------------------- #
    args_cfg = cfg["train_args"]
    training_args = TrainingArguments(
        output_dir           = args_cfg["output_dir"],
        per_device_train_batch_size = args_cfg["batch_size"],
        per_device_eval_batch_size  = args_cfg["batch_size"],
        gradient_accumulation_steps = args_cfg["gradient_accum_steps"],
        num_train_epochs     = args_cfg["num_epochs"],
        learning_rate        = args_cfg["learning_rate"],
        weight_decay         = args_cfg["weight_decay"],
        lr_scheduler_type    = args_cfg["lr_scheduler"],
        fp16                 = not is_bfloat16_supported(),
        bf16                 = is_bfloat16_supported(),
        evaluation_strategy  = "epoch",
        save_strategy        = "epoch",
        load_best_model_at_end = True,
        metric_for_best_model  = "eval_loss",
        greater_is_better      = False,
        seed                   = args_cfg["seed"],
        report_to              = "none",
    )

    trainer = SFTTrainer(
        model           = model,
        tokenizer       = tokenizer,
        train_dataset   = train_ds,
        eval_dataset    = val_ds,
        dataset_text_field = "text",
        max_seq_length  = 2048,
        dataset_num_proc= 2,
        packing         = False,
        args            = training_args,
        callbacks       = [EarlyStoppingCallback(early_stopping_patience=2)],
    )

    # --------------------- 4. Train & save ----------------------------- #
    FastLanguageModel.for_inference(model)
    trainer.train()
    model.save_pretrained(args_cfg["output_dir"])
    tokenizer.save_pretrained(args_cfg["output_dir"])
    print("✅  Fine-tuning finished – model saved to", args_cfg["output_dir"])


# --------------------------------------------------------------------- #
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cfg", required=True, help="Path to YAML config")
    args = p.parse_args()
    main(Path(args.cfg))
