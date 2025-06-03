# /models

Placeholder folder to store model weights locally.

* Running `scripts/download_models.sh` saves checkpoints here.
* The folder is **git‑ignored** (large files).
* In Docker mount it with:

```bash
-v $(pwd)/models:/workspace/models
```
