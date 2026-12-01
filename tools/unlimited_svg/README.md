# Unlimited-SVG (test harness)

Runs [baidu/Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG) (MIT, ~3.3B params / 0.5B active)
to redraw an image as SVG. Weights are downloaded to the Hugging Face cache on first run, not into this repo.

**Requirements:** x86-64 Linux, [`uv`](https://docs.astral.sh/uv/), NVIDIA GPU with BF16 support.

```bash
./setup.sh                      # one-time: creates .venv with pinned deps
./run.sh path/to/image.png      # writes output/output.svg (+ output/output.txt raw)
GPU=1 ./run.sh img.png out_dir  # pick GPU / output dir
```

Tip: use low temperature (the default is greedy) for diagrams/charts; the model card suggests
sampling at 0.5-0.8 for photos to avoid loops. For a vLLM server setup, see the model card.
