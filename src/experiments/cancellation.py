"""#3: the cancellation regime, a sampler that is right for the wrong reasons.

The two-axis decomposition is error(N) = D(N) + floor, with D(N) > 0 (few-step sampling
over-produces the rare region) and floor set by the model. In every learned model we
trained the floor was also positive (the score over-produces too), so the two axes add.
But the decomposition predicts that a model whose floor is NEGATIVE (it under-produces the
rare region, a majority pull) must CANCEL the positive discretization term at some budget:
there is an N where D(N) + floor = 0 and the fast sampler hits the true rare rate exactly,
for the wrong reasons, while being wrong at every other budget.

We construct such a model directly. The sampler uses a biased score: the true
three-Gaussian mixture, but with the rare component's weight shrunk by a factor `bias`
(and the two common weights renormalised up). This is a deliberate majority pull, the same
direction as the minority-sample literature's model bias. We then sweep the step count and
show the signed error crosses zero, and that the crossing budget matches the prediction
D(N) + floor = 0.

    PYTHONPATH=src python -m experiments.cancellation
"""
import json
from pathlib import Path

import numpy as np
import torch

from models import GaussianMixture, load_case, manifest, rare_region

ROOT = Path(__file__).resolve().parent.parent.parent
STEPS = [4, 8, 16, 32, 64, 128, 256, 512]
BIASES = [1.0, 0.5, 0.25]   # 1.0 = unbiased; <1 shrinks the rare weight (under-produce)


def quad(T, n):
    u = torch.linspace(1.0, 0.0, n + 1, dtype=torch.float64)
    return float(T) * u ** 2


def biased_weights(weights, bias):
    """Shrink the rare component's weight by `bias`, renormalise. bias<1 under-produces."""
    w = weights.clone()
    w[2] = w[2] * bias
    return w / w.sum()


def main():
    out_dir = ROOT / "results" / "cancellation"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Use the overlapping, genuinely-rare course cases where discretization is largest.
    cases = [c for c in manifest() if c["split"] == "development" and "r0.02_s0.8" in c["name"]]
    rows = []
    for c in cases:
        d = load_case(c["name"], c["split"], dtype=torch.float64)
        means, weights, bv = d["means"], d["weights"], d["base_variance"]
        T = d["terminal_variance"]
        true_rate = rare_region(d["reference"], means).double().mean().item() * 100
        for bias in BIASES:
            model = GaussianMixture(means, biased_weights(weights, bias), bv)
            for n in STEPS:
                out = model.sample(d["terminal"], quad(T, n))
                rate = rare_region(out, means).double().mean().item() * 100
                rows.append({"case": c["name"], "bias": bias, "steps": n,
                             "signed_error_pp": rate - true_rate})
        print(f"  {c['name']}: true rare {true_rate:.2f}%")

    # Aggregate over the 3 seeds: mean signed error per (bias, steps).
    agg = {}
    for bias in BIASES:
        for n in STEPS:
            sub = [r["signed_error_pp"] for r in rows if r["bias"] == bias and r["steps"] == n]
            agg[(bias, n)] = float(np.mean(sub))

    # Find each biased model's floor (error at 512 steps) and its zero-crossing budget.
    print("\nSigned rare-rate error (pp) vs steps, by rare-weight bias:")
    print(f"  {'bias':>5s}" + "".join(f"{str(s)+'st':>8s}" for s in STEPS) + f"{'floor':>8s}")
    crossings = {}
    for bias in BIASES:
        errs = [agg[(bias, n)] for n in STEPS]
        floor = agg[(bias, STEPS[-1])]
        # zero crossing: smallest adjacent pair straddling 0
        cross = None
        for i in range(len(STEPS) - 1):
            a, b = agg[(bias, STEPS[i])], agg[(bias, STEPS[i + 1])]
            if a * b <= 0 and a != b:
                cross = f"{STEPS[i]}-{STEPS[i+1]}"
                break
        crossings[bias] = cross
        print(f"  {bias:5.2f}" + "".join(f"{e:8.2f}" for e in errs) + f"{floor:8.2f}")
    print("\nzero-crossing budget (where over-production cancels the model under-production):")
    for bias in BIASES:
        print(f"  bias {bias}: floor {agg[(bias, STEPS[-1])]:+.2f} pp, crosses zero at N in {crossings[bias]}")

    result = {"steps": STEPS, "biases": BIASES,
              "signed_error": {f"{b}_{n}": agg[(b, n)] for b in BIASES for n in STEPS},
              "floors": {str(b): agg[(b, STEPS[-1])] for b in BIASES},
              "zero_crossings": {str(b): crossings[b] for b in BIASES}}
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2))
    print(f"\nsaved to {out_dir}")


if __name__ == "__main__":
    main()
