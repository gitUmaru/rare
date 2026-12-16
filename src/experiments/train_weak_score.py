"""Train deliberately weak score networks, one per development case.

The M5 network (results/learned_score) is accurate: its model error is 0.1 to 0.3 pp,
far below the sampler's step error. SENSITIVITY_LEARNED_SCORE.md found that accuracy
leaves the early-warning detector no model-error floor to exploit. This script trains a
much weaker network so that model error becomes comparable to step error, which is the
regime where a detector might finally pay for itself.

The network is weakened on three axes at once: fewer hidden units, shallower, fewer
training steps, and a small random subset of the training points. Checkpoints are saved
in the same format as results/learned_score so the sensitivity experiment's
--learned factory can load them from a different directory.

    PYTHONPATH=src python -m experiments.train_weak_score
"""
import argparse

import torch

from models import ROOT, load_case, manifest
from models.score_net import save_checkpoint, train_score_net

# Deliberately weak: small MLP, short training, little data. Tuned (see
# verify step in the doc) so model error is a few pp, not a fraction of one.
WEAK_CFG = {
    "steps": 1500,
    "batch": 128,
    "lr": 2e-3,
    "v_min": 1e-3,
    "v_max": 16.0,
    "hidden": 8,
    "depth": 1,
}
N_TRAIN = 300  # of the 6,000 available training points


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", default=str(ROOT / "results" / "learned_score_weak" / "checkpoints"))
    p.add_argument("--n-train", type=int, default=N_TRAIN)
    p.add_argument("--hidden", type=int, default=WEAK_CFG["hidden"])
    p.add_argument("--depth", type=int, default=WEAK_CFG["depth"])
    p.add_argument("--steps", type=int, default=WEAK_CFG["steps"])
    p.add_argument("--retrain", action="store_true")
    a = p.parse_args()

    cfg = dict(WEAK_CFG)
    cfg["hidden"], cfg["depth"], cfg["steps"] = a.hidden, a.depth, a.steps

    ck_dir = __import__("pathlib").Path(a.out_dir)
    ck_dir.mkdir(parents=True, exist_ok=True)

    cases = [c for c in manifest() if c["split"] == "development"]
    for c in cases:
        name = c["name"]
        path = ck_dir / f"{name}.pt"
        if path.exists() and not a.retrain:
            print(f"skip {name} (exists)")
            continue
        d = load_case(name, c["split"])
        pts = d["train"]
        # Fixed subset, seeded by the case, so the run is reproducible.
        gen = torch.Generator().manual_seed(c["seed"])
        idx = torch.randperm(len(pts), generator=gen)[: a.n_train]
        subset = pts[idx].numpy()
        print(f"training {name} on {len(subset)} points (hidden={a.hidden} depth={a.depth} steps={a.steps})")
        net, hist = train_score_net(subset, seed=c["seed"], **cfg)
        meta_cfg = dict(cfg)
        meta_cfg["n_train"] = a.n_train
        save_checkpoint(path, net, {"case": name, "train": meta_cfg, "history": hist})
    print(f"done; checkpoints in {ck_dir}")


if __name__ == "__main__":
    main()
