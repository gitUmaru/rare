"""Diffuse in the MNIST 2D latent: does fast sampling distort the rare digit 7?

This is the MNIST replication of the toy. mnist_latent.py shaped the ten digits into ten
2D blobs with 7 rare and loose. Here we train the repo's ScoreNet on those latents by
denoising score matching (no class labels), then run the same probability-flow sampler at
several step counts and both schedules, exactly as the Gaussian experiments.

The rare region is "closest to the digit-7 centroid", the direct analogue of the toy's
nearest-mean rule. Truth is the model's own 512-step run (we have no exact score for a
learned latent). We report the signed rare-rate error vs step count and the point-side
sensitivity detector's AUROC, and decode a grid of generated samples to view.

Run with the GPU Python 3.11 env:
    PY=$LOCALAPPDATA/Programs/Python/Python311/python.exe
    $PY -m experiments.latent_diffusion
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from models import Decoder, ScoreNet, train_score_net
from models.score_net import LearnedScore

ROOT = Path(__file__).resolve().parent.parent.parent
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
RARE_DIGIT = 7
TERMINAL_VAR = 64.0
STEPS = [4, 8, 16, 32, 128]
REF_STEPS = 512
SCHEDULES = ["uniform", "two_piece"]


# --- schedules (same families as the rest of the repo) -----------------------------

def uniform_grid(T, n):
    return float(T) * torch.linspace(1.0, 0.0, n + 1, dtype=torch.float64)


def two_piece_grid(T, n, cut=1.0):
    smax = float(T) ** 0.5
    k = max(1, round(0.5 * n))
    low = torch.linspace(cut, 0.0, k + 1, dtype=torch.float64)
    high = torch.linspace(smax, cut, n - k + 1, dtype=torch.float64)[:-1]
    g = torch.cat([high, low]) ** 2
    g[0] = float(T)
    return g


def grid(schedule, T, n):
    return uniform_grid(T, n) if schedule == "uniform" else two_piece_grid(T, n)


# --- rare region --------------------------------------------------------------------

def nearest_rare(z, centroids):
    d2 = ((z[:, None, :] - centroids[None, :, :]) ** 2).sum(2)
    return d2.argmin(1) == RARE_DIGIT


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ae-dir", default=str(ROOT / "results" / "mnist" / "ae"))
    p.add_argument("--out-dir", default=str(ROOT / "results" / "mnist" / "diffusion"))
    p.add_argument("--steps-train", type=int, default=20000)
    p.add_argument("--n-terminal", type=int, default=5000)
    p.add_argument("--retrain", action="store_true")
    a = p.parse_args()
    out_dir = Path(a.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    ae_dir = Path(a.ae_dir)

    lat = np.load(ae_dir / "latents.npz")
    Z = torch.as_tensor(lat["Z"], dtype=torch.float64)
    centroids = torch.as_tensor(lat["centroids"], dtype=torch.float64)
    true_rate = nearest_rare(Z, centroids).double().mean().item()
    print(f"latent 7-region rate in data: {true_rate*100:.3f}%")

    # Train (or load) a ScoreNet on the latents, no labels. v_min scaled to the latent.
    ck = out_dir / "score_net.pt"
    if ck.exists() and not a.retrain:
        from models import load_checkpoint
        net, meta = load_checkpoint(ck)
        v_min = meta["train"]["v_min"]
        print("loaded score net")
    else:
        v_min = 1e-2
        print("training score net on latents...")
        net, hist = train_score_net(Z.numpy(), seed=0, steps=a.steps_train, batch=512,
                                    v_min=v_min, v_max=TERMINAL_VAR, hidden=128, depth=3)
        from models import save_checkpoint
        save_checkpoint(ck, net, {"train": {"v_min": v_min, "v_max": TERMINAL_VAR}})
    model = LearnedScore(net, centroids, v_min=v_min)

    # Start points: draw from the fully-noised latent (data + terminal-variance noise).
    gen = torch.Generator().manual_seed(0)
    idx = torch.randint(0, len(Z), (a.n_terminal,), generator=gen)
    terminal = Z[idx] + (TERMINAL_VAR ** 0.5) * torch.randn(a.n_terminal, Z.shape[1], generator=gen, dtype=torch.float64)

    # Truth: the model's own REF_STEPS run (uniform).
    def sample(sch, n):
        return model.sample(terminal, grid(sch, TERMINAL_VAR, n))
    fine = nearest_rare(sample("uniform", REF_STEPS), centroids)
    fine_rate = fine.double().mean().item()
    print(f"model {REF_STEPS}-step rare rate (truth): {fine_rate*100:.3f}%")

    cells = []
    for sch in SCHEDULES:
        for n in STEPS:
            out = sample(sch, n)
            lab = nearest_rare(out, centroids)
            cell = {"schedule": sch, "steps": n,
                    "rate_pct": lab.double().mean().item() * 100,
                    "signed_error_pct": (lab.double().mean().item() - fine_rate) * 100,
                    "fast_rare": int(lab.sum()), "auroc_point": None}
            if n in (4, 8):
                g = grid(sch, TERMINAL_VAR, n)
                xs = terminal
                kck = max(1, n // 2)
                for k in range(kck):
                    xs = model.sample(xs, g[k:k + 2])
                v0 = float(g[kck])
                grp = nearest_rare(model.sample(xs, grid(sch, v0, n - kck)), centroids)
                spur = grp & ~fine
                if int(grp.sum()) > 30 and int(spur.sum()) > 5:
                    base = nearest_rare(model.sample(xs, grid(sch, v0, 16)), centroids)
                    z = torch.randn(4 * len(xs), Z.shape[1], dtype=xs.dtype, generator=gen)
                    var = Z.var(0).mean().item() + v0
                    kicked = xs.repeat(4, 1) + z * 0.2 * var ** 0.5
                    pl = nearest_rare(model.sample(kicked, grid(sch, v0, 16)), centroids).reshape(4, -1)
                    ps = (pl != base[None]).double().mean(0)
                    # local AUROC (reuse the simple rank formula)
                    s, lbl = ps[grp].double(), spur[grp].double()
                    pos, neg = lbl.sum().item(), (lbl == 0).sum().item()
                    if pos > 0 and neg > 0:
                        order = s.argsort()
                        ranks = torch.empty_like(order, dtype=torch.double)
                        ranks[order] = torch.arange(1, len(s) + 1, dtype=torch.double)
                        auc = (ranks[lbl == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)
                        cell["auroc_point"] = float(auc)
            cells.append(cell)
            print(f"  {sch:9s} {n:4d} steps: rate {cell['rate_pct']:.2f}%  signed err {cell['signed_error_pct']:+.2f} pp")

    # Decode a grid of generated samples (8 uniform steps) and some true 7s, for viewing.
    dec = Decoder(latent=Z.shape[1]).to("cpu")
    import torch as _t
    state = _t.load(ae_dir / "ae.pt", map_location="cpu")
    dec.load_state_dict(state["dec"]); dec.eval()
    with torch.no_grad():
        gen_samples = sample("two_piece", 8)[:64].float()
        imgs = dec(gen_samples).squeeze(1).numpy()
    np.savez_compressed(out_dir / "decoded_samples.npz", imgs=imgs,
                        latents=gen_samples.numpy())

    result = {"true_rate_pct": true_rate * 100, "model_ref_rate_pct": fine_rate * 100,
              "terminal_var": TERMINAL_VAR, "ref_steps": REF_STEPS, "cells": cells}
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2))
    print(f"\nsaved to {out_dir}")


if __name__ == "__main__":
    main()
