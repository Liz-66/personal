#!/bin/zsh
# 英音口语教练 MVP 一键启动
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="/Users/liz/.workbuddy/binaries/python/envs/default/bin/python"

echo "启动 http://127.0.0.1:8000"
cd "$ROOT/backend"
exec "$PY" -m uvicorn app.main:app --host 0.0.0.0 --port 8000
