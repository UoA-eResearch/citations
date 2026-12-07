"""Download the classifier model at a pinned revision into data/models/ (git-ignored).

  venv/bin/python -I code/download_model.py   (HF token read from ~/.config/hf/token, passed only to this process)
"""
import os
from pathlib import Path
from huggingface_hub import snapshot_download

RUN = Path(__file__).resolve().parents[1]
REPO, REV = "Qwen/Qwen3-32B-AWQ", "0499c3ac83fdef8810b907a23894ba91e95eddd8"
tok = open(os.path.expanduser("~/.config/hf/token")).read().strip()
p = snapshot_download(REPO, revision=REV, local_dir=RUN / "data" / "models" / "Qwen3-32B-AWQ", token=tok, max_workers=16)
print("downloaded", p, flush=True)
