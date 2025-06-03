# Training Pipelines – SOLVE‑Med

This folder contains **self‑contained, Python‑only pipelines** to re‑train
the two core components of SOLVE‑Med:

| Script | Purpose |
|--------|---------|
| `scripts/train_classifier.py` | fine‑tune the **Router Agent** (multilabel DistilBERT) |
| `scripts/train_slm.py`        | fine‑tune a **Small Language Model** (4‑bit Llama via Unsloth) |
| `scripts/data_utils.py`       | helper functions (dataset loading, prompt formatting) |
| `scripts/cfg/*.yaml`          | editable hyper‑parameter & dataset configs |

> **Dataset note**  
> Original forum dumps are *single‑label*.  
> `data_utils.single_to_multi_hot()` converts each label to a multi‑hot
> vector so the classifier can emit multiple specialties when necessary.

---

## 0 · Install extra dependencies

First install the **runtime** deps:

```bash
pip install -r backend/requirements.txt
```

Then the **training‑only** extras:

```bash
pip install -r training/requirements-train.txt
```

`training/requirements-train.txt` contains

```
pandas
scikit-learn
pyyaml
tensorboard
tqdm
```


## 1 · Multilabel classifier

```bash
python training/scripts/train_classifier.py \
       --cfg training/scripts/cfg/distilbert_multilingual.yaml \
       --data.root_dir /absolute/path/to/csvs
```

Outputs:

* HF checkpoint in `train_args.output_dir`
* `label_mapping.json` (id ↔ label)
* TensorBoard logs (`runs/…`)

### Edit hyper‑params

```yaml
learning_rate: 2e-5
weight_decay : 0.01
alpha        : 0.7   # focal‑loss α
gamma        : 1.5   # focal‑loss γ
```

---

## 2 · Small Language Model

```bash
python training/scripts/train_slm.py \
       --cfg training/scripts/cfg/slm_dermatology.yaml
```

Config keys:

* `base_model`   – any 4‑bit checkpoint hosted on HF  
* `prompt.template` – instruction + input slots (`{question}`, `{answer}`)  
* `data.*` – paths / column names  
* `train_args.*` – batch size, LR, epochs …

The script loads the quantised model with **Unsloth**, runs *SFTTrainer*
with early stopping, and saves the best checkpoint + tokenizer to
`train_args.output_dir`.

---

## 3 · Environment variables (optional)

```
HF_HOME=/data/hf_cache          # local cache for model downloads
TRAIN_OUTPUT_ROOT=./outputs     # base dir for checkpoints
```

Set them in `.env` or export in your shell to keep weights outside the
repo and avoid repeated downloads.

---

Happy training!
