#!/bin/bash
cd "$(dirname "$0")"
for runtime in "$HOME"/.cache/codex-runtimes/*/dependencies/python/bin/python python3; do
if command -v "$runtime" >/dev/null; then exec "$runtime" studio.py; fi
done
