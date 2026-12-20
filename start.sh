#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for tool in python3 curl ffmpeg ffprobe; do
  if ! command -v "$tool" >/dev/null; then
    printf 'BLOCKED: missing %s. Install it through a trusted local package manager, then rerun this same command. No payment or login is needed for data.\n' "$tool" >&2
    exit 1
  fi
done
python3 -m unittest -v
python3 run.py
