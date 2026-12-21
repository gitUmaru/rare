"""Option A: does the two-axis additivity transfer to the MNIST latent?

On the Gaussian toy we showed the signed rare-rate error decomposes as
    error(score, steps) ~ discretization(steps) + model_bias_floor(score),
with the two axes orthogonal and additive. That used the exact score. Here we test
whether the same decomposition holds on the MNIST latent, where every score is learned
and the floor is real and not known in advance.

We take three latent score nets of decreasing quality (strong, mid, weak), measure each
one's model-bias floor as its rare-rate error at a large step budget, then sweep the step
count and check whether the signed error at each (score, steps) cell equals
discretization(steps) + floor(score) to within noise.

Run with the GPU Python 3.11 env:
    PY=$LOCALAPPDATA/Programs/Python/Python311/python.exe
    $PY -m experiments.mnist_additivity
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from models import ScoreNet, train_score_net, save_checkpoint, load_checkpoint
from models.score_net import LearnedScore

ROOT = Path(__file__).resolve().parent.parent.parent
TERMINAL_VAR = 64.0
REF_STEPS = 512
STEPS = [4, 8, 16, 32, 128]
RARE = 7

# Three qualities on the model-bias axis. "strong" reuses the main run if present.
CONFIGS = {
    "strong": {"hidden": 128, "depth": 3, "steps": 20000},
    "mid":    {"hidden": 32,  "depth": 2, "steps": 4000},
    "weak":   {"hidden": 8,   "depth": 1, "steps": 1200},
}


def uni(T, n):
    return float(T) * torch.linspace(1.0, 0.0, n + 1, dtype=torch.float64)


def two_piece(T, n, cut=1.0):
    smax = float(T) ** 0.5
    k = max(1, round(0.5 * n))
    low = torch.linspace(cut, 0.0, k + 1, dtype=torch.float64)
    high = torch.linspace(smax, cut, n - k + 1, dtype=torch.float64)[:-1]
    g = torch.cat([high, low]) ** 2
    g[0] = float(T)
    return g


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ae-dir", default=str(ROOT / "results" / "mnist" / "ae"))
    p.add_argument("--out-dir", default=str(ROOT / "results" / "mnist" / "additivity"))
    p.add_argument("--schedule", choices=["uniform", "two_piece"], default="two_piece")
    p.add_argument("--retrain", action="store_true")
    a = p.parse_args()
    out_dir = Path(a.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    grid = (lambda T, n: uni(T, n)) if a.schedule == "uniform" else (lambda T, n: two_piece(T, n))

    lat = np.load(Path(a.ae_dir) / "latents.npz")
    Z = torch.as_tensor(lat["Z"], dtype=torch.float64)
    C = torch.as_tensor(lat["centroids"], dtype=torch.float64)

    def rr(x):
        return ((x[:, None, :] - C[None]) ** 2).sum(2).argmin(1) == RARE

    # Train or load the three score nets.
    models = {}
    for name, cfg in CONFIGS.items():
        ck = out_dir / f"score_{name}.pt"
        if name == "strong" and (ROOT / "results" / "mnist" / "diffusion" / "score_net.pt").exists() and not a.retrain:
            net, meta = load_checkpoint(ROOT / "results" / "mnist" / "diffusion" / "score_net.pt")
            vmin = meta["train"]["v_min"]
        elif ck.exists() and not a.retrain:
            net, meta = load_checkpoint(ck); vmin = meta["train"]["v_min"]
        else:
            vmin = 1e-2
            print(f"training {name} latent score net {cfg}")
            net, _ = train_score_net(Z.numpy(), seed=0, v_min=vmin, v_max=TERMINAL_VAR, **cfg)
            save_checkpoint(ck, net, {"train": {"v_min": vmin, "v_max": TERMINAL_VAR, **cfg}})
        models[name] = LearnedScore(net, C, v_min=vmin)

    # Shared start points.
    gen = torch.Generator().manual_seed(0)
    idx = torch.randint(0, len(Z), (5000,), generator=gen)
    terminal = Z[idx] + (TERMINAL_VAR ** 0.5) * torch.randn(5000, Z.shape[1], generator=gen, dtype=torch.float64)

    # Truth = the EXACT reference rare rate is unavailable; use each model's own 512-step
    # run as its floor reference is wrong for additivity (it would zero the floor). Instead,
    # grade every score against the STRONG model's 512-step run as the best available proxy
    # for the true latent rare rate, so model bias is measured on one common ruler.
    truth = rr(models["strong"].sample(terminal, uni(TERMINAL_VAR, REF_STEPS))).double().mean().item()
    print(f"common truth (strong 512-step 7-rate): {truth*100:.3f}%")

    # Floor of each score = its own error at the big budget on this common ruler.
    floors = {}
    for name, m in models.items():
        r = rr(m.sample(terminal, grid(TERMINAL_VAR, REF_STEPS))).double().mean().item()
        floors[name] = (r - truth) * 100
    print("model-bias floors (pp, vs common truth):", {k: round(v, 2) for k, v in floors.items()})

    # Sweep steps x score, record signed error vs common truth.
    rows = []
    for name, m in models.items():
        for n in STEPS:
            r = rr(m.sample(terminal, grid(TERMINAL_VAR, n))).double().mean().item()
            rows.append({"score": name, "steps": n, "signed_error_pp": (r - truth) * 100})

    # Additivity test: residual = error - floor(score) should be nearly independent of score
    # and equal the common discretization curve.
    print("\nSigned error (pp) by score x steps, and error minus that score's floor:")
    print(f"  {'score':7s}" + "".join(f"{str(s)+'st':>9s}" for s in STEPS))
    resid = {}
    for name in CONFIGS:
        errs = {n: next(x["signed_error_pp"] for x in rows if x["score"] == name and x["steps"] == n) for n in STEPS}
        print(f"  {name:7s}" + "".join(f"{errs[s]:9.2f}" for s in STEPS))
        resid[name] = {n: errs[n] - floors[name] for n in STEPS}
    print(f"\n  minus floor (should collapse onto one discretization curve):")
    print(f"  {'score':7s}" + "".join(f"{str(s)+'st':>9s}" for s in STEPS))
    for name in CONFIGS:
        print(f"  {name:7s}" + "".join(f"{resid[name][s]:9.2f}" for s in STEPS))
    # spread across scores at each step after subtracting floor = additivity error
    spreads = {n: max(resid[name][n] for name in CONFIGS) - min(resid[name][n] for name in CONFIGS) for n in STEPS}
    print("\n  spread across scores after subtracting floor (pp; small = additive):",
          {n: round(v, 2) for n, v in spreads.items()})

    result = {"truth_pct": truth * 100, "floors_pp": floors, "schedule": a.schedule,
              "rows": rows, "residual_minus_floor": resid, "additivity_spread_pp": spreads}
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2))
    print(f"\nsaved to {out_dir}")


if __name__ == "__main__":
    main()
