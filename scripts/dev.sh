#!/usr/bin/env bash
set -euo pipefail
source .venv/Scripts/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
