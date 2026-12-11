"""Learned step schedules: choose where the N sampler steps go by gradient descent.

A schedule is a decreasing list of noise variances v_0 = 16 > v_1 > ... > v_N = 0.
Here it is built from N free numbers (logits): a softmax turns them into N positive
step sizes in sigma = sqrt(v) that add up to sigma_max = 4, so every grid starts at 16,
ends at 0 and decreases, whatever the logits are. All-zero logits give equal steps in
sigma, which is the starter's "quadratic" schedule, so training starts from there.

The quantity we care about, the share of samples in the rare region, uses a hard
nearest-mean label and has no gradient. Training uses a smooth version instead,
sigmoid(margin / tau), where margin is how much closer a point is to the rare mean
than to the nearest common mean. As tau shrinks it approaches the hard label. Results
are always graded with the hard label.
"""

import math

import torch
from torch import nn

from .mixture import GaussianMixture

SIGMA = 0.35
TERMINAL_VARIANCE = 16.0


def grid_from_logits(theta, terminal_variance=TERMINAL_VARIANCE):
    """Map N logits (shape [N] or [B, N]) to grids of N + 1 decreasing variances."""
    smax = math.sqrt(terminal_variance)
    steps = smax * torch.softmax(theta, dim=-1)
    sigma = smax - torch.cumsum(steps, dim=-1)
    head = torch.full(theta.shape[:-1] + (1,), smax, dtype=theta.dtype)
    tail = torch.zeros(theta.shape[:-1] + (1,), dtype=theta.dtype)
    sigma = torch.cat([head, sigma[..., :-1].clamp(min=0.0), tail], dim=-1)
    return sigma ** 2


def euler_sample(model, x, grid):
    for v, next_v in zip(grid[:-1], grid[1:]):
        x = x + (next_v - v) * (-0.5 * model.score(x, v))
    return x


def soft_rare(x, means, tau):
    d2 = ((x[:, None, :] - means[None, :, :]) ** 2).sum(-1)
    margin = torch.minimum(d2[:, 0], d2[:, 1]) - d2[:, 2]
    return torch.sigmoid(margin / tau)


def build_mixture(separation, weight):
    means = torch.tensor([[-separation, 0.0], [separation, 0.0], [0.0, separation]], dtype=torch.float64)
    weights = torch.tensor([(1.0 - weight) / 2, (1.0 - weight) / 2, weight], dtype=torch.float64)
    return means, weights


def exact_region_probability(separation, weight, sigma=SIGMA):
    a = separation / (math.sqrt(2.0) * sigma)
    upper = 0.5 * math.erfc(-a / math.sqrt(2.0))
    lower = 1.0 - upper
    return (1.0 - weight) * upper * lower + weight * upper ** 2


def draw_starts(means, weights, n, gen, terminal_variance=TERMINAL_VARIANCE, sigma=SIGMA):
    """Exact starting points: a draw from the data blurred by noise variance 16."""
    u = torch.rand(n, generator=gen, dtype=torch.float64)
    comp = torch.searchsorted(torch.cumsum(weights, 0), u).clamp(max=2)
    noise = torch.randn(n, 2, generator=gen, dtype=torch.float64)
    return means[comp] + math.sqrt(sigma ** 2 + terminal_variance) * noise


def tau_at(it, iters, start=0.2, end=0.02):
    return start * (end / start) ** (it / max(iters - 1, 1))


def layout_loss(grid, separation, weight, n, gen, tau):
    """Squared rare-region error (smooth label) for one layout and one grid."""
    means, weights = build_mixture(separation, weight)
    model = GaussianMixture(means, weights, SIGMA ** 2)
    x = euler_sample(model, draw_starts(means, weights, n, gen), grid)
    q = soft_rare(x, means, tau * separation ** 2).mean()
    return (q - exact_region_probability(separation, weight)) ** 2


class ScheduleNet(nn.Module):
    """Layout in, schedule out: (separation, rare weight) -> N logits.

    The last layer starts at zero, so before training the network outputs the
    quadratic schedule for every layout.
    """

    def __init__(self, steps, hidden=64):
        super().__init__()
        self.steps = steps
        self.net = nn.Sequential(nn.Linear(2, hidden), nn.SiLU(), nn.Linear(hidden, hidden), nn.SiLU(),
                                 nn.Linear(hidden, steps))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)
        self.double()

    def forward(self, separation, weight):
        f = torch.tensor([math.log(separation / 1.2), math.log(weight / 0.03) / 1.5], dtype=torch.float64)
        return self.net(f)


def random_layout(gen, s_range=(0.4, 4.0), w_range=(0.005, 0.2)):
    """Separation and weight drawn log-uniformly over the range of Umar's sweep."""
    u = torch.rand(2, generator=gen, dtype=torch.float64)
    s = math.exp(math.log(s_range[0]) + float(u[0]) * (math.log(s_range[1]) - math.log(s_range[0])))
    w = math.exp(math.log(w_range[0]) + float(u[1]) * (math.log(w_range[1]) - math.log(w_range[0])))
    return s, w


def fit_layout(separation, weight, steps, *, iters=300, n=8192, lr=0.05, seed=0):
    """Level 1: tune one schedule for one known layout. Returns logits and score evaluations used."""
    gen = torch.Generator().manual_seed(seed)
    theta = torch.zeros(steps, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([theta], lr=lr)
    for it in range(iters):
        loss = layout_loss(grid_from_logits(theta), separation, weight, n, gen, tau_at(it, iters))
        opt.zero_grad()
        loss.backward()
        opt.step()
    return theta.detach(), iters * n * steps


def fit_shared(steps, *, iters=1500, layouts_per_iter=4, n=4096, lr=0.05, seed=0):
    """Level 2: one schedule for every layout, trained on random layouts."""
    gen = torch.Generator().manual_seed(seed)
    theta = torch.zeros(steps, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([theta], lr=lr)
    for it in range(iters):
        grid = grid_from_logits(theta)
        loss = sum(layout_loss(grid, *random_layout(gen), n, gen, tau_at(it, iters))
                   for _ in range(layouts_per_iter)) / layouts_per_iter
        opt.zero_grad()
        loss.backward()
        opt.step()
    return theta.detach(), iters * layouts_per_iter * n * steps


def fit_network(steps, *, iters=1500, layouts_per_iter=4, n=4096, lr=3e-3, seed=0):
    """Level 3: a network that maps the layout to its own schedule."""
    gen = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    net = ScheduleNet(steps)
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=iters)
    for it in range(iters):
        loss = 0.0
        for _ in range(layouts_per_iter):
            s, w = random_layout(gen)
            loss = loss + layout_loss(grid_from_logits(net(s, w)), s, w, n, gen, tau_at(it, iters))
        loss = loss / layouts_per_iter
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    return net.eval(), iters * layouts_per_iter * n * steps
