# Generalization reading order

Read these files in order after the foundation and sensitivity sections.

1. [`GENERALIZE_FIVE_GAUSSIAN.md`](GENERALIZE_FIVE_GAUSSIAN.md) , tests the sampler-side findings on four common Gaussians plus one rare Gaussian.
2. [`LEARNED_SCHEDULE_FIVE.md`](LEARNED_SCHEDULE_FIVE.md) , tests whether the learned schedules, trained only on three-component layouts, still beat the hand-made schedules on four common Gaussians plus one rare Gaussian.
3. [`MNIST_REPLICATION.md`](MNIST_REPLICATION.md) , reproduces the rare-rate effect on a learned MNIST latent with digit 7 as the rare class.
4. [`MNIST_ADDITIVITY.md`](MNIST_ADDITIVITY.md) , tests whether the discretization-plus-model-bias decomposition transfers to the MNIST latent.
5. [`LEARNED_SCHEDULE_MNIST.md`](LEARNED_SCHEDULE_MNIST.md) , tests whether the learned schedules, trained on three Gaussian blobs, transfer to the MNIST latent (ten digit blobs, 7 rare, learned score).

For the project-wide route, return to [`../README.md`](../README.md).
