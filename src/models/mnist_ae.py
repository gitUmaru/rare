"""MNIST autoencoder that maps each digit to a 2D latent blob.

Used by experiments/mnist_latent.py to turn MNIST into the toy: a small encoder maps
each digit to a 2D latent, a class-center loss (applied in the experiment) shapes the
ten digits into ten Gaussian-like blobs, and the decoder reconstructs images for
visualization. The score model then diffuses in this latent space, reusing ScoreNet.
"""
import torch
import torch.nn as nn

LATENT_DIM = 2


class Encoder(nn.Module):
    """28x28x1 image -> `latent`-dim code."""

    def __init__(self, latent=LATENT_DIM):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 32, 3, 2, 1), nn.SiLU(),      # 28 -> 14
            nn.Conv2d(32, 64, 3, 2, 1), nn.SiLU(),     # 14 -> 7
            nn.Conv2d(64, 64, 3, 2, 1), nn.SiLU(),     # 7 -> 4
            nn.Flatten(), nn.Linear(64 * 4 * 4, 128), nn.SiLU(),
            nn.Linear(128, latent))

    def forward(self, x):
        return self.net(x)


class Decoder(nn.Module):
    """`latent`-dim code -> 28x28x1 image in [0, 1]."""

    def __init__(self, latent=LATENT_DIM):
        super().__init__()
        self.fc = nn.Sequential(nn.Linear(latent, 128), nn.SiLU(), nn.Linear(128, 64 * 4 * 4), nn.SiLU())
        self.net = nn.Sequential(
            nn.ConvTranspose2d(64, 64, 3, 2, 1, output_padding=0), nn.SiLU(),   # 4 -> 7
            nn.ConvTranspose2d(64, 32, 3, 2, 1, output_padding=1), nn.SiLU(),   # 7 -> 14
            nn.ConvTranspose2d(32, 1, 3, 2, 1, output_padding=1), nn.Sigmoid()) # 14 -> 28

    def forward(self, z):
        return self.net(self.fc(z).view(-1, 64, 4, 4))
