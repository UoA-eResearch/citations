"""Train one arm x seed (plan.md sections 1 and 3). Never reads real diffraction data.

  venv/bin/python -I code/train.py --arm A --seed 0 [--steps 40000] [--tag main] [--max-minutes 180]
    -> data/models/<tag>/<arm>_s<seed>.pt, results/tables/synval/<tag>/<arm>_s<seed>.json, logs (stdout)
"""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import Renderer, factors_on  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
NCLS = 99
VAL_SEED = 20261205
N_VAL = 4096


# ---- data -------------------------------------------------------------------------------------------------------------
def load_peaks(path=None):
    z = np.load(path or (RUN / "data" / "peaks" / "all.npz"))
    ok = z["status"] == 0
    P = {k: z[k][ok] for k in ("d", "I", "hkl", "recip")}
    meta = {k: z[k][ok] for k in ("ids", "formula", "eg")}
    val = np.array([int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 == 0 for f in meta["formula"]])
    return P, meta, val


# ---- model ------------------------------------------------------------------------------------------------------------
class Block(nn.Module):
    def __init__(self, cin, cout, stride):
        super().__init__()
        self.c1 = nn.Conv1d(cin, cout, 7, stride, 3, bias=False)
        self.b1 = nn.BatchNorm1d(cout)
        self.c2 = nn.Conv1d(cout, cout, 7, 1, 3, bias=False)
        self.b2 = nn.BatchNorm1d(cout)
        self.sc = None
        if stride != 1 or cin != cout:
            self.sc = nn.Sequential(nn.Conv1d(cin, cout, 1, stride, bias=False), nn.BatchNorm1d(cout))

    def forward(self, x):
        h = F.relu(self.b1(self.c1(x)))
        h = self.b2(self.c2(h))
        return F.relu(h + (x if self.sc is None else self.sc(x)))


class ResNet1D(nn.Module):
    def __init__(self, chans=(32, 64, 64, 128, 128, 256), ncls=NCLS):
        super().__init__()
        self.stem = nn.Sequential(nn.Conv1d(1, 32, 15, 2, 7, bias=False), nn.BatchNorm1d(32), nn.ReLU())
        layers, cin = [], 32
        for c in chans:
            layers += [Block(cin, c, 2), Block(c, c, 1)]
            cin = c
        self.body = nn.Sequential(*layers)
        self.head = nn.Linear(2 * cin, ncls)

    def forward(self, x):
        h = self.body(self.stem(x[:, None, :]))
        return self.head(torch.cat([h.mean(-1), h.amax(-1)], 1))


# ---- training ---------------------------------------------------------------------------------------------------------
def lr_at(step, total, base=1e-3, warm=1000):
    if step < warm:
        return base * (step + 1) / warm
    return base * 0.5 * (1 + math.cos(math.pi * (step - warm) / max(1, total - warm)))


def render_batch(R, idx_pool, B, g, gnoise, on):
    n = idx_pool.shape[0]
    idx = idx_pool[torch.randint(0, n, (B,), device=R.dev, generator=g)]
    imp = idx_pool[torch.randint(0, n, (B,), device=R.dev, generator=g)]
    D = R.draw(B, g)
    D["gen"] = gnoise
    D = R.apply_arm(D, on)
    return idx, R.render(idx, D, imp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--steps", type=int, default=40000)
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--tag", default="main")
    ap.add_argument("--max-minutes", type=float, default=180)
    ap.add_argument("--log-every", type=int, default=500)
    ap.add_argument("--peaks-file", default=None, help="pilot only: a partial merge of peak shards")
    a = ap.parse_args()
    on = factors_on(a.arm)
    t0 = time.time()
    torch.manual_seed(a.seed); np.random.seed(a.seed)
    torch.backends.cudnn.benchmark = True
    dev = "cuda"
    P, meta, val = load_peaks(a.peaks_file)
    R = Renderer(P, dev)
    y_all = torch.as_tensor(meta["eg"].astype(np.int64) - 1, device=dev)
    assert int(y_all.min()) >= 0 and int(y_all.max()) < NCLS
    tr_idx = torch.as_tensor(np.flatnonzero(~val), device=dev)
    va_idx = torch.as_tensor(np.flatnonzero(val), device=dev)
    print(f"arm {a.arm} seed {a.seed}: factors on {sorted(on)}; train {len(tr_idx)} val {len(va_idx)} structures",
          flush=True)
    model = ResNet1D().to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    g = torch.Generator(device=dev); g.manual_seed(1000 + a.seed)
    gn = torch.Generator(device=dev); gn.manual_seed(2000 + a.seed)
    curve, capped, step = [], False, 0
    tl = time.time(); run_loss = 0.0
    for step in range(a.steps):
        for pg in opt.param_groups:
            pg["lr"] = lr_at(step, a.steps)
        with torch.no_grad():
            idx, x = render_batch(R, tr_idx, a.batch, g, gn, on)
        y = y_all[idx]
        model.train()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = F.cross_entropy(model(x), y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        run_loss += float(loss.detach()) if (step + 1) % 50 == 0 else 0.0
        if (step + 1) % a.log_every == 0:
            el = time.time() - tl
            avg = run_loss / (a.log_every / 50)
            curve.append({"step": step + 1, "loss": avg, "sec": round(time.time() - t0, 1)})
            print(f"step {step + 1}: loss {avg:.4f}, {a.log_every * a.batch / el:.0f} patterns/s, "
                  f"lr {lr_at(step, a.steps):.2e}", flush=True)
            tl = time.time(); run_loss = 0.0
        if (time.time() - t0) / 60 > a.max_minutes:
            capped = True
            print(f"hard cap reached at step {step + 1}", flush=True)
            break
    # final checkpoint (no selection) and synthetic validation (S8) with the arm's own recipe, fixed seed
    out_m = RUN / "data" / "models" / a.tag
    out_m.mkdir(parents=True, exist_ok=True)
    torch.save({"model": model.state_dict(), "arm": a.arm, "seed": a.seed, "steps_done": step + 1,
                "capped": capped}, out_m / f"{a.arm}_s{a.seed}.pt")
    model.eval()
    gv = torch.Generator(device=dev); gv.manual_seed(VAL_SEED)
    gvn = torch.Generator(device=dev); gvn.manual_seed(VAL_SEED + 1)
    c1 = c5 = n = 0
    with torch.no_grad():
        for _ in range(N_VAL // 256):
            idx, x = render_batch(R, va_idx, 256, gv, gvn, on)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lo = model(x).float()
            t5 = lo.topk(5, 1).indices
            yy = y_all[idx]
            c1 += int((t5[:, 0] == yy).sum()); c5 += int((t5 == yy[:, None]).any(1).sum()); n += len(yy)
    res = {"arm": a.arm, "seed": a.seed, "steps_planned": a.steps, "steps_done": step + 1, "capped": capped,
           "synval_top1": c1 / n, "synval_top5": c5 / n, "synval_n": n, "minutes": round((time.time() - t0) / 60, 1),
           "curve": curve, "train_structures": int(len(tr_idx)), "val_structures": int(len(va_idx))}
    out_t = RUN / "results" / "tables" / "synval" / a.tag
    out_t.mkdir(parents=True, exist_ok=True)
    (out_t / f"{a.arm}_s{a.seed}.json").write_text(json.dumps(res, indent=1))
    print("DONE", json.dumps({k: v for k, v in res.items() if k != "curve"}), flush=True)


if __name__ == "__main__":
    main()
