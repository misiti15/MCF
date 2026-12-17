#!/usr/bin/env bash
# Weekly Session replay refresh (owner 2026-12-17) - unattended entry point for the Saturday scheduled task.
# Reporting only: no orders, no setup / exit / risk / config change. Market data read-only; Alpaca keys only from the
# environment (ALPACA_API_KEY / ALPACA_SECRET_KEY), never printed. Prints a 5-line summary on stdout; progress on stderr.
# Usage: research/replay_weekly/run.sh [extra args for run.py, e.g. --jobs 3 --graveyard --end 2026-12-18]
# Educational only - not financial advice.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
exec python research/replay_weekly/run.py "$@"
