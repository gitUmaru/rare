"""Learned score: a small noise-conditioned MLP trained by denoising score matching.

The exact score in `mixture.py` is a formula that knows the three blob centres.
Here a network has to learn the same arrow field from the 6,000 training points only.

Training recipe (course README, section on the learned score):
    take a clean training point x0, a noise variance v and eps ~ N(0, I),
    form the noisy point x = x0 + sqrt(v) * eps,
    and fit the score target -eps / sqrt(v).

The network predicts the noise eps (it outputs eps_hat), and the score is
-eps_hat / sqrt(v). Minimising ||eps_hat - eps||^2 is the same as minimising
v * ||score_hat - (-eps / sqrt(v))||^2, which is denoising score matching with the
usual weight lambda(v) = v (Song et al., 2021). The weight keeps the loss finite as v
gets small, where the raw target -eps / sqrt(v) blows up.

Smallest variance: v is drawn from [v_min, v_max] during training, and at sampling
time any v below v_min is clamped up to v_min, both in the network input and in the
division by sqrt(v). Each blob has variance 0.1225, so the true score at noise v
depends on 0.1225 + v, and replacing v < 1e-3 by 1e-3 changes that by under 1%.
"""

import copy
import math

import torch
from torch import nn

from .mixture import rare_region


class ScoreNet(nn.Module):
    """MLP that maps (noisy point, noise level) to a noise prediction eps_hat.

    Inputs are rescaled so the network sees numbers of order one at every noise
    level: the point is divided by its expected spread sqrt(data_var + v), and the
    noise level enters as log(v) plus a few sine/cosine features of it.
    """

    def __init__(self, data_var, hidden=128, depth=3, n_freq=4):
        super().__init__()
        self.register_buffer("data_var", torch.tensor(float(data_var)))
        self.register_buffer("freqs", 2.0 ** torch.arange(n_freq, dtype=torch.float32))
        layers, width = [], 2 + 1 + 2 * n_freq
        for _ in range(depth):
            layers += [nn.Linear(width, hidden), nn.SiLU()]
            width = hidden
        layers.append(nn.Linear(width, 2))
        self.net = nn.Sequential(*layers)

    def forward(self, x, v):
        v = v.reshape(-1, 1)
        x_in = x / torch.sqrt(self.data_var + v)
        t = torch.log(v) / 4.0
        feats = torch.cat([torch.sin(t * self.freqs), torch.cos(t * self.freqs)], dim=1)
        return self.net(torch.cat([x_in, t, feats], dim=1))


def sample_log_uniform(n, v_min, v_max, gen):
    u = torch.rand(n, 1, generator=gen)
    return torch.exp(math.log(v_min) + u * (math.log(v_max) - math.log(v_min)))


def dsm_loss(net, x0, v_min, v_max, gen):
    """Denoising score matching loss for one batch of clean points x0."""
    v = sample_log_uniform(len(x0), v_min, v_max, gen)
    eps = torch.randn(x0.shape, generator=gen)
    x = x0 + torch.sqrt(v) * eps
    return ((net(x, v) - eps) ** 2).sum(dim=1).mean()


def train_score_net(train_points, *, seed=0, steps=20000, batch=512, lr=2e-3,
                    v_min=1e-3, v_max=16.0, hidden=128, depth=3, val_frac=0.1,
                    ema_decay=0.999, log_every=2000, log=print):
    """Fit a ScoreNet on the training points only.

    A random 10% of the training points is held out to watch the loss for
    overfitting. It is never used to fit the weights. Returns the EMA copy of the
    network (a running average of the weights, which is smoother than the raw
    weights) and a history of train and held-out losses.
    """
    gen = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    pts = torch.as_tensor(train_points, dtype=torch.float32)
    perm = torch.randperm(len(pts), generator=gen)
    n_val = int(round(val_frac * len(pts)))
    val, fit = pts[perm[:n_val]], pts[perm[n_val:]]

    net = ScoreNet(data_var=float(fit.var(dim=0).mean()), hidden=hidden, depth=depth)
    ema = copy.deepcopy(net).requires_grad_(False)
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps)
    val_gen = torch.Generator().manual_seed(seed + 1)
    history = []

    for step in range(1, steps + 1):
        idx = torch.randint(len(fit), (batch,), generator=gen)
        loss = dsm_loss(net, fit[idx], v_min, v_max, gen)
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        with torch.no_grad():
            for p_ema, p in zip(ema.parameters(), net.parameters()):
                p_ema.lerp_(p, 1 - ema_decay)
        if step % log_every == 0 or step == steps:
            with torch.no_grad():
                val_gen.manual_seed(seed + 1)
                reps = [dsm_loss(ema, val, v_min, v_max, val_gen).item() for _ in range(8)]
            history.append({"step": step, "train_loss": loss.item(), "val_loss": sum(reps) / len(reps)})
            if log:
                log(f"  step {step:6d}  train {loss.item():.4f}  held-out {history[-1]['val_loss']:.4f}")
    return ema, history


class LearnedScore:
    """Drop-in replacement for GaussianMixture that uses a trained ScoreNet.

    It has the same `score`, `sample` and `rare_region` methods, so every sampler and
    metric in the repo works with it unchanged. `means` is only used to label the rare
    region when grading the output, never by the score itself.
    """

    def __init__(self, net, means, v_min=1e-3):
        self.net = net.eval()
        self.means = torch.as_tensor(means)
        self.v_min = float(v_min)

    @torch.no_grad()
    def score(self, x, v):
        v_eff = max(float(v), self.v_min)
        vv = torch.full((len(x), 1), v_eff, dtype=torch.float32)
        eps_hat = self.net(x.to(torch.float32), vv)
        return (-eps_hat / math.sqrt(v_eff)).to(x.dtype)

    def sample(self, terminal, grid):
        x = terminal.clone()
        for v, next_v in zip(grid[:-1], grid[1:]):
            x = x + (next_v - v) * (-0.5 * self.score(x, v))
        return x

    def rare_region(self, x):
        return rare_region(x, self.means)

    def perturb_weights(self, rel_w, gen):
        """Return a copy with Gaussian noise added to every weight tensor.

        Each parameter tensor gets noise of standard deviation rel_w times that
        tensor's own standard deviation, so every layer is perturbed in proportion
        to its own scale (buffers such as data_var and freqs are left untouched).
        This is the model-side analogue of the point nudge: it probes how sensitive
        the output is to the learned parameters, in the spirit of Fisher information.
        """
        net = copy.deepcopy(self.net)
        with torch.no_grad():
            for p in net.parameters():
                scale = rel_w * float(p.detach().std()) if p.numel() > 1 else rel_w
                p.add_(torch.randn(p.shape, generator=gen) * scale)
        return LearnedScore(net, self.means, v_min=self.v_min)


def save_checkpoint(path, net, meta):
    torch.save({"state_dict": net.state_dict(), "data_var": float(net.data_var),
                "hidden": net.net[0].out_features,
                "depth": sum(isinstance(m, nn.Linear) for m in net.net) - 1,
                "meta": meta}, path)


def load_checkpoint(path):
    ck = torch.load(path, weights_only=False)
    net = ScoreNet(ck["data_var"], hidden=ck["hidden"], depth=ck["depth"])
    net.load_state_dict(ck["state_dict"])
    return net.eval(), ck["meta"]
