#!/usr/bin/env bash
source .venv/bin/activate 2>/dev/null || echo "⚠︎ activate venv manually"
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
