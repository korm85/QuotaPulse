#!/usr/bin/env bash
# Usage: ./run.sh IMAGE [OUTPUT_DIR]   (env: GPU=0)
set -euo pipefail
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || ./setup.sh
IMG="$(realpath "${1:?usage: run.sh IMAGE [OUTPUT_DIR]}")"
CUDA_VISIBLE_DEVICES="${GPU:-0}" .venv/bin/python infer_hf.py "$IMG" "${2:-output}"
