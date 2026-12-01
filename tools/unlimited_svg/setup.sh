#!/usr/bin/env bash
# Create an isolated venv with the pinned deps from the Unlimited-SVG model card.
set -euo pipefail
cd "$(dirname "$0")"
command -v uv >/dev/null || { echo "Install uv first: https://docs.astral.sh/uv/" >&2; exit 1; }
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python \
  torch==2.6.0 torchvision==0.21.0 transformers==4.46.3 tokenizers==0.20.3 \
  safetensors==0.8.0 pillow==13.0.0 einops==0.8.2 addict==2.4.0 \
  easydict==1.14 accelerate==1.16.0 requests==2.34.2 huggingface_hub==0.36.0
echo "Done. Run: ./run.sh /path/to/image.png"
