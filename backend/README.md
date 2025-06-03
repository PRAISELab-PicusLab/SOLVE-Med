# Medical-QA **Backend**

*Multi-SLM inference server built with **FastAPI + Unsloth***  

This folder contains **only the serving stack**; every fine-tuning script
lives in the top-level `training/` directory.

---

## Folder layout

```
backend/
├─ app/                # FastAPI application
│   ├─ api/            # routers, schemas
│   │   └─ routers/
│   │       ├─ answer.py         # full pipeline
│   │       ├─ slm.py            # single-SLM endpoint
│   │       ├─ translate.py
│   │       └─ chat.py           # multi-turn chat + reformulation
│   ├─ core/           # orchestrator, SLM loader, classifier wrapper, reform
│   ├─ data/           # static YAML/JSON (model registries)
│   ├─ prompts/        # Jinja2 prompt templates
│   └─ utils/          # misc helpers
├─ docker/             # runtime Dockerfile
├─ models/             # (git-ignored) local cache of HF checkpoints
├─ scripts/            # helper bash scripts (.sh)
└─ requirements.txt    # runtime dependencies
```

---

## Quick start (local)

```bash
./scripts/init_project.sh backend      # create venv + install deps
cd backend
cp .env.example .env                   # add HF / Azure tokens
uvicorn app.api.main:app --reload      # Swagger → http://localhost:8000/docs
```

### Optional · download base checkpoints

```bash
bash scripts/download_models.sh        # saves under backend/models/
```

---

## Quick start (Docker)

```bash
docker build -t solve-med-backend docker/
docker run --gpus all -p 8000:8000 \
           --env-file ../.env \
           -v $(pwd)/models:/workspace/backend/models \
           solve-med-backend
```

---

## Environment variables

| Var | Description |
|-----|-------------|
| `APP_HF_TOKEN`              | Hugging Face access token (model download) |
| `APP_LOAD_STRATEGY`         | `low_mem` (stream SLMs) · `full_mem` (keep all in VRAM) |
| `APP_DEFAULT_ORCHESTRATOR`  | Orchestrator ID in `app/data/orchestrators.yaml` |
| `APP_AZURE_KEY` / `APP_AZURE_REGION` | Needed only for `/translate` |
| *(optional)* `HF_HOME`      | Custom cache dir for HF models |

---

## Key REST endpoints

| Route | Method | Body schema | Description |
|-------|--------|-------------|-------------|
| `/answer`                    | **POST** | `{ text }` | Full pipeline → classify, run selected SLMs, fuse answer |
| `/chat/answer`               | **POST** | `{ thread: [ {role, content} ] }` | Multi-turn chat: history is reformulated with **the same 9 B orchestrator**, then passed to full pipeline<br>Query-param `orchestrator=<id>` to override |
| `/answer_slm/{category}`     | **POST** | `{ text }` | Force **one** SLM (no 9 B fusion) |
| `/translate`                 | **POST** | `{ text, direction }` | Tiny wrapper around Azure Translator |

Full OpenAPI schema available at **`/docs`** (Swagger UI) or `/redoc`.

---

## Development tips

* On Colab / T4 set `APP_LOAD_STRATEGY=low_mem`: keeps the 9 B orchestrator
  loaded once and streams SLMs on-demand, fitting into 15 GB VRAM.
* `chat/answer` automatically uses **the same** orchestrator for both
  history reformulation and final fusion – no hard-coded Gemma.
* Logs are handled by **loguru**; change level with `LOGURU_LEVEL=DEBUG|INFO`.
* If you created a top-level `Makefile`, `make dev` / `make docker`
  wrap the local + container commands above.

---

## Re-training

Fine-tuning scripts are **outside** this folder.  
See [`training/README.md`](../training/README.md) for the full CLI pipelines
(classifier & specialist LLMs).
