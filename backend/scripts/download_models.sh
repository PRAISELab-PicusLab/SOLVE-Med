#!/usr/bin/env bash
set -e
DEST="../models"
mkdir -p "$DEST"

echo "↳ Downloading Gemma 9B 4-bit"
huggingface-cli download unsloth/gemma-2-9b-it-bnb-4bit \
  --local-dir "$DEST/gemma9b_4bit" --resume

# Add your SLM checkpoints here
# hughf download your-org/your-slm --local-dir "$DEST/slm_cardiology"
