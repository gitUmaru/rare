"""Generate 5-component mixtures: four common Gaussians plus one rare one.

Mirrors src/starter/generate_data.py but with five components, to test whether the
findings from the three-component data (steps fix discretization error, overlap drives
the size of it, the two error axes add) survive a non-bimodal layout with more modes.

The four common blobs sit on a square at radius `separation` (compass points NE, NW,
SW, SE); the rare blob sits straight north at distance `separation` from the origin, so
it has its own Voronoi wedge between the two northern common blobs. The rare region is
"closest to the rare mean (component index 4)", the same nearest-mean rule as the
three-component data, generalized to five means.

    PYTHONPATH=src python -m experiments.generate_data5
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent


def layout(separation):
    """Four common means on a square at radius `separation`, rare mean due north."""
    r = separation
    d = r / np.sqrt(2.0)
    common = np.array([[d, d], [-d, d], [-d, -d], [d, -d]])   # NE, NW, SW, SE
    rare = np.array([[0.0, r]])                                # due north
    return np.vstack([common, rare])                           # rare is index 4


def draw(rng, n, means, weights, variance):
    comp = rng.choice(len(weights), size=n, p=weights)
    return (means[comp] + rng.normal(0, np.sqrt(variance), (n, 2))).astype(np.float32)


def main():
    out_root = ROOT / "data5"
    cases = []
    configs = [("development", r, s) for r in [0.02, 0.08] for s in [0.8, 2.0]]
    for split, rarity, separation in configs:
        (out_root / split).mkdir(parents=True, exist_ok=True)
        for seed in [940, 941, 942]:
            rng = np.random.default_rng(
                np.random.SeedSequence([seed, int(rarity * 1000), int(separation * 10), 5]))
            means = layout(separation)
            common_w = (1.0 - rarity) / 4.0
            weights = np.array([common_w, common_w, common_w, common_w, rarity])
            basevar = 0.35 ** 2
            terminalvar = 16.0
            name = f"dev5_r{rarity:.2f}_s{separation:.1f}_seed{seed}"
            np.savez_compressed(
                out_root / split / f"{name}.npz",
                means=means, weights=weights,
                base_variance=np.array(basevar), terminal_variance=np.array(terminalvar),
                train=draw(rng, 6000, means, weights, basevar),
                reference=draw(rng, 50000, means, weights, basevar),
                terminal=draw(rng, 5000, means, weights, basevar + terminalvar))
            cases.append(dict(name=name, split=split, seed=seed, rare_weight=rarity,
                              separation=separation, n_train=6000, n_reference=50000,
                              n_terminal=5000, n_components=5, rare_index=4))
    (out_root / "manifest.json").write_text(
        json.dumps({"source": "Synthetic 5-component Gaussian mixtures (4 common + 1 rare).",
                    "cases": cases}, indent=2))
    print(f"wrote {len(cases)} five-component cases to {out_root}")


if __name__ == "__main__":
    main()
