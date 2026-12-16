"""MNIST replication: make each digit a blob in a 2D latent, with 7 rare.

This turns MNIST into the toy. A small autoencoder maps each digit to a 2D latent, with
a class-center loss that pulls each image toward its class centroid and pushes the
centroids apart, so the ten digits become ten Gaussian-like blobs. Digit 7 is subsampled
to 2% of the training set, so its blob is rare, the direct analogue of the rare Gaussian.

Downstream (latent_diffusion.py) trains the repo's ScoreNet on these latents and runs the
exact same probability-flow sampler, schedules, and detectors. The decoder is kept only
to visualize generated samples.

Run with the GPU Python 3.11 env:
    PY=$LOCALAPPDATA/Programs/Python/Python311/python.exe
    $PY -m experiments.mnist_latent --epochs 12
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
import torchvision
import torchvision.transforms as T

from models import Decoder, Encoder
from models.mnist_ae import LATENT_DIM

ROOT = Path(__file__).resolve().parent.parent.parent
RARE_DIGIT = 7
RARE_FRAC = 0.02          # keep this fraction of the 7s
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def build_rare_dataset(seed=0):
    """Full MNIST, but keep only RARE_FRAC of the 7s, so 7 is the rare class."""
    tf = T.ToTensor()
    ds = torchvision.datasets.MNIST(root=str(ROOT / "data_mnist"), train=True, download=True, transform=tf)
    labels = np.array(ds.targets)
    rng = np.random.default_rng(seed)
    keep = []
    for digit in range(10):
        idx = np.where(labels == digit)[0]
        if digit == RARE_DIGIT:
            idx = rng.choice(idx, size=int(round(RARE_FRAC * len(idx))), replace=False)
        keep.append(idx)
    keep = np.concatenate(keep)
    rng.shuffle(keep)
    return ds, keep


def train(epochs, seed, out_dir, push_w=1.0, center_w=1.0):
    torch.manual_seed(seed)
    ds, keep = build_rare_dataset(seed)
    X = torch.stack([ds[i][0] for i in keep]).to(DEVICE)         # (N,1,28,28)
    y = torch.tensor([int(ds.targets[i]) for i in keep], device=DEVICE)
    print(f"dataset: {len(X)} images; class counts "
          f"{ {d: int((y==d).sum()) for d in range(10)} }")

    enc, dec = Encoder().to(DEVICE), Decoder().to(DEVICE)
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), lr=2e-3)
    bs = 256
    n = len(X)
    for ep in range(epochs):
        perm = torch.randperm(n, device=DEVICE)
        tot = {"rec": 0.0, "ctr": 0.0, "psh": 0.0}
        nb = 0
        for i in range(0, n, bs):
            idx = perm[i:i + bs]
            xb, yb = X[idx], y[idx]
            z = enc(xb)
            xr = dec(z)
            rec = ((xr - xb) ** 2).mean()
            # class-center loss: pull each latent to its class centroid (batch estimate)
            centroids = torch.stack([z[yb == d].mean(0) if (yb == d).any()
                                     else z.mean(0).detach() for d in range(10)])
            ctr = ((z - centroids[yb]) ** 2).sum(1).mean()
            # push centroids apart (hinge on pairwise distance)
            present = [d for d in range(10) if (yb == d).any()]
            if len(present) > 1:
                C = centroids[present]
                dmat = torch.cdist(C, C)
                mask = ~torch.eye(len(present), dtype=torch.bool, device=DEVICE)
                psh = torch.relu(4.0 - dmat[mask]).mean()
            else:
                psh = torch.zeros((), device=DEVICE)
            loss = rec + center_w * ctr + push_w * psh
            opt.zero_grad(); loss.backward(); opt.step()
            tot["rec"] += rec.item(); tot["ctr"] += ctr.item(); tot["psh"] += psh.item(); nb += 1
        print(f"epoch {ep+1:2d}  rec {tot['rec']/nb:.4f}  center {tot['ctr']/nb:.4f}  push {tot['psh']/nb:.4f}")

    # Encode everything to latents and record per-class centroids.
    enc.eval()
    with torch.no_grad():
        Z = torch.cat([enc(X[i:i+1024]) for i in range(0, n, 1024)]).cpu()
    ylab = y.cpu()
    centroids = torch.stack([Z[ylab == d].mean(0) for d in range(10)])
    spread = torch.stack([Z[ylab == d].std(0).mean() for d in range(10)])

    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    torch.save({"enc": enc.state_dict(), "dec": dec.state_dict(),
                "centroids": centroids, "rare_digit": RARE_DIGIT, "latent_dim": LATENT_DIM}, out_dir / "ae.pt")
    np.savez_compressed(out_dir / "latents.npz", Z=Z.numpy(), y=ylab.numpy(),
                        centroids=centroids.numpy())
    rare_rate = float((ylab == RARE_DIGIT).float().mean())
    summary = {"n": n, "rare_digit": RARE_DIGIT, "rare_train_frac": rare_rate,
               "class_counts": {d: int((ylab == d).sum()) for d in range(10)},
               "centroids": centroids.tolist(),
               "class_spread_mean": {d: float(spread[d]) for d in range(10)}}
    (out_dir / "ae_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"\nlatent 7 blob: centroid {centroids[RARE_DIGIT].tolist()}, spread {spread[RARE_DIGIT]:.3f}")
    print(f"saved to {out_dir}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=12)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out-dir", default=str(ROOT / "results" / "mnist" / "ae"))
    a = p.parse_args()
    train(a.epochs, a.seed, a.out_dir)


if __name__ == "__main__":
    main()
