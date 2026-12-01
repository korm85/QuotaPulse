"""Image -> SVG with baidu/Unlimited-SVG (Transformers path from the model card)."""
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import torch
from PIL import Image, ImageOps
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file
from transformers import AutoModel, AutoTokenizer

MODEL = "baidu/Unlimited-SVG"
image_path = sys.argv[1]
out_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "output")
out_dir.mkdir(parents=True, exist_ok=True)

if not torch.cuda.is_available():
    sys.exit("An NVIDIA GPU with BF16 support is required.")


def flatten_alpha(image):
    if image.mode not in ("RGBA", "LA", "PA") and "transparency" not in image.info:
        return image.convert("RGB")
    rgba = image.convert("RGBA")
    white = Image.new("RGB", rgba.size, (255, 255, 255))
    white.paste(rgba, mask=rgba.getchannel("A"))
    return white


model_path = snapshot_download(MODEL)
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
options = {"low_cpu_mem_usage": True}
weights = list(Path(model_path).glob("model*.safetensors"))
if len(weights) == 1:
    with safe_open(weights[0], framework="pt", device="cpu") as shard:
        if shard.metadata() is None:
            options = {"low_cpu_mem_usage": False, "state_dict": load_file(weights[0])}

model = AutoModel.from_pretrained(
    model_path, trust_remote_code=True, use_safetensors=True,
    torch_dtype=torch.bfloat16, attn_implementation="eager", **options,
).eval().cuda()
_generate = model.generate


def generate(*args, **kwargs):
    kwargs.pop("temperature", None)
    kwargs.update(max_new_tokens=30000, no_repeat_ngram_size=0,
                  do_sample=False, repetition_penalty=1)
    return _generate(*args, **kwargs)


model.generate = generate
with TemporaryDirectory() as tmp:
    prepared = Path(tmp) / "input.png"
    with Image.open(image_path) as image:
        ImageOps.pad(
            flatten_alpha(ImageOps.exif_transpose(image)), (2048, 2048),
            method=Image.Resampling.BICUBIC, color=(127, 127, 127),
        ).save(prepared)
    with torch.inference_mode():
        raw = model.infer(
            tokenizer, prompt="<image> SVG:", image_file=str(prepared),
            output_path=tmp, base_size=2048, image_size=2048,
            crop_mode=False, eval_mode=True,
        )

(out_dir / "output.txt").write_text(raw, encoding="utf-8")
match = re.search(r"<svg\b.*?</svg>", raw, re.DOTALL)
if match is None:
    sys.exit(f"Incomplete SVG. See {out_dir / 'output.txt'}")
svg = match.group()
ElementTree.fromstring(svg)
(out_dir / "output.svg").write_text(svg, encoding="utf-8")
print(f"Wrote {out_dir / 'output.svg'}")
