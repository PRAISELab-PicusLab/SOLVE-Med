"""
Utility functions for classifier training.
"""

from pathlib import Path
from typing import Dict, List

import pandas as pd
from datasets import Dataset
from transformers import AutoTokenizer


def preprocess_text(text: str) -> str:
    """Very simple lower-casing pre-processing."""
    return text.lower()


def single_to_multi_hot(label_id: int, num_classes: int) -> List[int]:
    vec = [0] * num_classes
    vec[label_id] = 1
    return vec


def load_dataset_as_hf(
    csv_path: Path,
    text_column: str,
    label_column: str,
    label2id: Dict[str, int],
    tokenizer: AutoTokenizer,
    max_length: int = 512,
) -> Dataset:
    """
    • Reads a CSV
    • Applies lower-case
    • Maps single-label → multi-hot
    • Tokenizes
    • Returns a HF Dataset ready for Trainer
    """
    df = pd.read_csv(csv_path)
    df[text_column] = df[text_column].apply(preprocess_text)
    df["label_id"] = df[label_column].map(label2id)
    df["labels"] = df["label_id"].apply(
        lambda x: single_to_multi_hot(x, num_classes=len(label2id))
    )

    ds = Dataset.from_pandas(df[[text_column, "labels"]])

    def tokenize(batch):
        return tokenizer(
            batch[text_column],
            truncation=True,
            padding="max_length",
            max_length=max_length,
        )

    ds = (
        ds.map(tokenize, batched=True)
        .remove_columns([text_column])
        .cast_column("labels", {"dtype": "float32", "shape": (len(label2id),)})
        .with_format("torch")
    )
    return ds
