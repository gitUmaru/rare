# Related work, honestly

This note places the project against the closest prior work and is deliberate about three
separate things: what we **adopted** (methods and framing taken wholesale from others),
what was **already known** (results we reproduce or rely on, not discover), and what this
investigation **adds** (the narrow parts that are genuinely new). The short version: almost
every method here is borrowed, the phenomenon is known in nearby forms, and the contribution
is a measurement and a separation that the exact-score toy makes possible and the cited
real-data papers structurally cannot do.

> [!NOTE]
> Citations were checked against a web search (December 2025). The minority-sample papers
> (ICLR 2024, ECCV 2024), the collapse-error paper (arXiv:2508.16154, NeurIPS 2024
> workshop), the critical-periods paper (ICLR 2026, Lee, Dias, Chiang, Lunga), and the
> committor paper (arXiv:2610.05645) were all confirmed to exist with the stated content.
> The geometry-aware discretization paper (arXiv:2605.08392) was not re-verified here;
> treat it as a pointer. A few 2026 arXiv dates are genuine (ICLR 2026 cycle), not errors.

## 1. What we adopted (methods taken from others, unchanged)

None of the machinery is ours. We use it as published.

- **The probability-flow ODE and score framing.** Song et al. (2021), *Score-Based
  Generative Modeling through SDEs* (arXiv:2011.13456), and the DDPM objective of Ho et al.
  (2020, arXiv:2006.11239). The deterministic sampler we rush is their probability-flow ODE;
  the starter code hands it to us.
- **Denoising score matching.** The learned-score network is trained by DSM with the
  standard $\lambda(v) = v$ weighting (Song et al., 2021). We add nothing to the objective.
- **Noise schedule / step spacing as a design axis.** Karras et al. (2022), *EDM*
  (arXiv:2206.00364), separate schedule, discretization, and solver as independent choices.
  Our schedule comparison and the `edm_7` baseline are directly their framing; our other
  schedule names (`power`, `two_piece`, `geometric`) are our own parameterizations, not
  methods from the literature.
- **Tweedie's formula and the minority score.** The reconstruction-based bias detector is
  the minority score of Um, Lee, Ye (2023/2024, *Don't Play Favorites*, ICLR 2024,
  arXiv:2301.12334) and its inference-time double-Tweedie form in Um, Ye (2024,
  *Self-Guided Generation of Minority Samples*, ECCV 2024, arXiv:2407.11555). We
  re-implement it; we do not propose it.
- **The sensitivity idea, and its closest precedent.** The nudge-and-see-if-it-flips
  detector is adapted from the critical-period work of Lee, Dias, Chiang, Lunga
  (*Understanding the Learning Phases in Self-Supervised Learning via Critical Periods*,
  ICLR 2026), which uses perturbation experiments and Fisher Information to measure how
  sensitive a model is; we moved its time axis from "training epoch" to "noise level".
  But the **closest prior work to our detector is the committor** of Khilar (*When Does a
  Diffusion Model Decide What to Draw?*, arXiv:2610.05645): pause the sampler at a noise
  level, restart from the half-finished image many times, and count how often each class
  comes out. That is almost exactly our point-side sensitivity score (we count label
  flips under a nudge; they count class outcomes over restarts), and they even borrow the
  "committor" term from the study of rare transitions in chemistry. We did not know of
  this paper when building the detector; the idea is effectively theirs, independently
  arrived at, and they apply it on CIFAR-10. Notably they also report that correcting
  class proportions inside the sampler fixes commitment, which is adjacent to our
  rare-rate finding. This is the single most important "we are not first" flag in the
  project.
- **Sliced Wasserstein** as a cheap distribution distance, a standard tool, used as a quality
  check beyond the rare rate.

If the project were judged on new methodology, it would score low, and that is the honest
read. Everything above is a tool we picked up.

## 2. What was already known (results we rely on or reproduce)

Several of our "findings" are confirmations of things the literature already establishes.

- **Discretization error shrinks with more steps, roughly with the step size.** This is the
  content of the probability-flow ODE convergence theory: Chen et al. (2022,
  arXiv:2209.11215) and the sharp TV-distance analysis of Li et al. / Chen, Chewi et al.
  (arXiv:2408.02320), plus the clean Euler-error treatment in arXiv:2506.08337. Our
  error-against-steps curves re-observe this; we do not prove it.
- **Diffusion models are biased against low-density (minority) samples.** Um et al. establish
  this and trace it to the majority-biased Bayes-optimal denoiser. Sehwag et al. (2022,
  CVPR) observed uniform sampling draws mostly from high-density regions. Our weak-network
  "model bias" is the same phenomenon, induced deliberately.
- **Class-imbalanced / long-tailed diffusion under-generates tail classes.** A whole line of
  work studies exactly the setting our MNIST replication builds (a rare class in an otherwise
  common dataset): Class-Balancing Diffusion Models (Qin et al., CVPR 2023), and follow-ups on
  long-tailed and tail-class diffusion (e.g. arXiv:2507.09052; Rodriguez et al., 2026; the
  tail-imbalance equalizer, 2025). They document that tail classes are produced with lower
  diversity and fidelity and propose training-time fixes. Our MNIST result (digit 7 rare) is
  in the same territory; the difference is that we study the *sampler-step* effect on the
  rare-class rate with the model held fixed, rather than fixing the training objective.
- **Few-step generators lose rare modes.** SubFlow (Lin et al., arXiv:2604.12273) reports that
  few-step flow-matching models concentrate on dominant modes and neglect rare ones, tracing
  it to averaging distortion under the MSE objective. This is close to our over-production
  finding in spirit, on the flow-matching side.
- **Deterministic (ODE) samplers over-concentrate.** Zhang, Liao, Wu, Zou (2025,
  *On the Collapse Errors Induced by the Deterministic Sampler*, arXiv:2508.16154, unverified)
  show ODE samplers over-concentrate mass and tie it to score misfitting at high noise. Our
  over-production of the rare wedge is consistent with their collapse; they reached it first,
  on richer data.
- **Minority score equals score-matching error.** The identity we lean on (a sample's
  "minority-ness" is the model's noise-prediction error on it) is proved by Um et al., not us.
- **Step placement matters, and can be optimized.** Watson et al. (2021), Sabour et al.
  (2024, *Align Your Steps*), and EDM already make schedule choice a tunable design axis and
  optimize it. Our learned schedule is a small instance of this known idea, specialized to the
  rare-region target.

So "more steps help", "models under-produce minorities", "ODE samplers over-concentrate", and
"step placement is tunable" are all prior knowledge. We reproduce them in a controlled setting.

## 3. What this investigation adds (the narrow, genuine parts)

The contribution is not a method. It is a set of measurements and one clean separation that
the exact-score toy enables and the cited real-data papers cannot perform. Stated honestly and
at its real size:

1. **Rare-event fidelity as the measured quantity, against a known answer.** The fast-sampler
   literature reports aggregate quality (FID, likelihood); the minority-sample literature tries
   to *generate more* rare samples. Neither asks whether cutting steps makes a *known* rare
   event appear at the *wrong rate*, with the true rate known by construction. We measure
   exactly that: the signed rare-region error against budget, with Wilson intervals, and a
   "safe budget" reading. This is a reframing and a measurement, not a new technique, and its
   value depends on the toy giving a ground-truth rare rate that real data lacks.

2. **Separating the two error axes with an exact score.** This is the part we would actually
   defend as new. Because we hold the score exact, we can turn discretization error on and off
   (step count) independently of model bias (exact vs weak network), and show they are
   **orthogonal and additive** on the rare rate: steps remove a fixed slab of discretization,
   and the residual equals the model-bias floor. Zhang et al. (2025) explicitly *cannot*
   separate these two on a trained model; they say so. The exact-score toy is the controlled
   experiment their setting is missing. The result is modest, but it is a genuine thing their
   paper leaves open.

3. **A detector taxonomy validated against ground truth.** We show that point-side sensitivity
   catches discretization, weight-perturbation catches variance (not bias), and the
   minority-score catches low-density bias but ranks the spurious-rare label *backwards*,
   because model bias (under-production) and sampler overshoot (over-production) have opposite
   sign. Honesty check: the point-side sensitivity score itself is **not new**, it is
   essentially the committor of Khilar (arXiv:2610.05645), and the minority score is Um et
   al.'s. What is new is putting three detector types side by side and validating each against
   an **exact ground-truth bias map**, which shows the minority score is anti-correlated with
   the rare-rate error. No minority-score or committor paper can show that, because none has an
   exact bias map to grade against. So the contribution is the comparison and the ground-truth
   validation, not the detectors.

4. **An honest negative result on cheap detection.** We show a per-trajectory early-warning
   detector does not pay for itself at matched cost against simply spending the budget on
   steps or a better schedule. Negative, carefully costed, and not something the cited work
   reports because none of it frames detection as a cost-matched gate.

5. **Replication and generalization checks.** Extending to four common plus one rare Gaussian,
   and to MNIST with digit 7 as a rare latent blob, shows the over-production effect is not an
   artifact of the two-blob toy. These are replications, not new results, and we label them as
   such. We also verify the effect on Zhang et al.'s own TID (collapse-error) metric, so it is
   not an artefact of our rare-rate measure; and we show the additive decomposition *transfers*
   from the exact-score toy to a learned MNIST latent (the residual after subtracting each
   score's floor collapses to one curve, spread 0.04 to 0.64 pp). The transfer is the step that
   makes the separation more than a toy fact.

6. **A ground-truth-free safe-budget rule.** Because the discretization curve $D(N)$ is
   model-independent, we can predict the smallest step budget at which a sampler's rare rate has
   converged, using only a reference curve shape and a two-point pilot, with no true rare rate.
   It is exact in 9 of 12 held-out cases and within one budget tier in all 12. This converts the
   decomposition from a description into a predictor, which is the thing Zhang et al.'s tangled
   setting cannot give, since they cannot isolate $D(N)$.

7. **An explained cancellation regime ("right for the wrong reasons").** The decomposition
   predicts that a model that *under*-produces the rare region (negative floor, the majority
   pull the minority-sample papers describe) must hit the true rare rate exactly at one budget,
   where few-step over-production cancels its bias, and be wrong elsewhere. We construct it: a
   biased mixture crosses zero at a budget that tracks its floor (64 to 128 steps at bias 0.5,
   32 to 64 at bias 0.25, never when unbiased). This is a concrete trap, tuning steps to match a
   target rare rate on a biased model lands on this misleading budget, and the decomposition is
   what makes it visible. We have not seen this stated elsewhere, though it is a direct
   consequence of combining the known over- and under-production effects.

## 4. The honest limits of the contribution

- **It is a toy.** Every genuinely new claim depends on having the exact score and the true
  rare rate, which real data does not provide. The MNIST replication uses a learned-latent
  proxy and is a sketch, not a measured boundary.
- **The novel pieces are narrow.** "We measured rare-event fidelity and separated two error
  axes in a controlled toy" is a workshop-grade contribution, not a flagship one. We do not
  claim a new sampler, solver, schedule method, or detector.
- **Some prior work we position against is unverified.** The collapse-error and geometry-aware
  discretization papers (arXiv:2508.16154, arXiv:2605.08392) carry future-reading dates and
  were read from search summaries; our "they cannot separate the axes" contrast rests on their
  stated framing, which should be checked against the final papers before any formal claim.
- **We did not compare against stronger baselines where it would hurt.** Higher-order solvers
  (DPM-Solver, DEIS) would reduce the discretization error our simple Euler sampler shows; we
  deliberately use first-order Euler, so our error magnitudes are an upper bound on what a good
  solver would leave, not a statement that fast sampling is broken in general.

## 5. One-paragraph positioning

The methods are borrowed (probability-flow ODE, DSM, EDM schedules, the minority score,
Tweedie, and the nudge detector, which is essentially the committor), and the phenomena are
known (steps fix discretization, models under-produce minorities, ODE samplers
over-concentrate, few-step generators drop rare modes, schedules are tunable). The single
closest piece of prior work is Khilar's committor (arXiv:2610.05645), which independently
built the same restart-and-count detector on CIFAR-10 and also found that fixing class
proportions inside the sampler helps; we were not first to that idea. What this work adds is
enabled entirely by the exact-score toy: it measures rare-event fidelity against a known
true rate, cleanly separates discretization error from model bias and shows they are additive
(validated on Zhang et al.'s own TID metric and shown to transfer to a learned MNIST latent),
turns that separation into a ground-truth-free safe-budget predictor (exact in 9 of 12
held-out cases), and uses it to construct and explain a cancellation regime where a biased
fast sampler is right for the wrong reasons. The closest real-data papers (Um et al. on
minority samples, Zhang et al. on collapse error, Khilar on the committor) cannot do any of
this because they lack an exact score to separate the axes. The contribution is a controlled
separation plus its two consequences, not a new algorithm, and it is honestly workshop-scale,
but the predictor and the cancellation trap are the parts that are genuinely new rather than
reproduced.

## References (as cited above; verify before formal use)

- Ho, Jain, Abbeel (2020). Denoising Diffusion Probabilistic Models. arXiv:2006.11239.
- Song, Sohl-Dickstein, Kingma, Kumar, Ermon, Poole (2021). Score-Based Generative Modeling
  through SDEs. ICLR. arXiv:2011.13456.
- Karras, Aittala, Aila, Laine (2022). Elucidating the Design Space of Diffusion Models (EDM).
  NeurIPS. arXiv:2206.00364.
- Song, Meng, Ermon (2021). Denoising Diffusion Implicit Models (DDIM). ICLR. arXiv:2010.02502.
- Lu, Zhou, Bao, Chen, Li, Zhu (2022). DPM-Solver. NeurIPS. arXiv:2206.00927.
- Zhang, Chen (2023). Fast Sampling with Exponential Integrator (DEIS). ICLR. arXiv:2204.13902.
- Chen, Chewi, Li, Li, Salim, Zhang (2022). Sampling is as easy as learning the score.
  arXiv:2209.11215.
- Li, Wei, Chi, Chen (2024). A sharp convergence theory for probability flow ODEs.
  arXiv:2408.02320.
- Sehwag, Hazirbas, Gordo, Ozgenel, Canton Ferrer (2022). Generating high fidelity data from
  low-density regions. CVPR. arXiv:2203.17260.
- Um, Lee, Ye (2024). Don't Play Favorites: Minority Guidance. ICLR. arXiv:2301.12334.
- Um, Ye (2024). Self-Guided Generation of Minority Samples. ECCV. arXiv:2407.11555.
- Qin, Zheng, Yao, Zhou, Zhang (2023). Class-Balancing Diffusion Models. CVPR. arXiv:2305.00562.
- Lin, Shi, Ye et al. (2026). SubFlow: Sub-mode Conditioned Flow Matching. arXiv:2604.12273.
- Watson, Ho, Norouzi, Chan (2021). Learning to Efficiently Sample. arXiv:2106.03802.
- Sabour, Fidler, Kreis (2024). Align Your Steps. arXiv:2404.14507.
- Lee, Kim, Ye (2023). Minimizing Trajectory Curvature of ODE-based Generative Models. ICML.
  arXiv:2301.12003.
- Khilar (2026). When Does a Diffusion Model Decide What to Draw? (the committor).
  arXiv:2610.05645. Closest prior work to our detector; verified to exist.
- Zhang, Liao, Wu, Zou (2024/2025). On the Collapse Errors Induced by the Deterministic
  Sampler. arXiv:2508.16154 (NeurIPS 2024 workshop). Verified.
- Lee, Dias, Chiang, Lunga (2026). Understanding the Learning Phases in Self-Supervised
  Learning via Critical Periods. ICLR. arXiv/proceedings verified.
- Hurault, Moreau, Peyré (2026, not re-verified). Geometry-Aware Discretization Error of
  Diffusion Models. arXiv:2605.08392.
