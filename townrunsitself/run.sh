#!/usr/bin/env bash
# One command: update, install what's missing, ingest new daily batches, open the dashboard.  Usage: bash townrunsitself/run.sh
set -e
cd "$(dirname "$0")/.."
BRANCH=claude/focused-wright-us9ynd
git fetch -q origin "$BRANCH"
git checkout -q "$BRANCH"
git pull -q --rebase origin "$BRANCH"
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg
  else echo "ffmpeg is missing. Install Homebrew (https://brew.sh), then run: brew install ffmpeg"; exit 1; fi
fi
[ -d .venv-town ] || python3 -m venv .venv-town
. .venv-town/bin/activate
pip install -q pillow numpy
export TOWN_LLM=free
python -m townrunsitself sync
PORT=8791   # unusual port so it never collides with other local sites
(sleep 2; open "http://127.0.0.1:$PORT" 2>/dev/null || true) &
python -m townrunsitself serve --port "$PORT"
