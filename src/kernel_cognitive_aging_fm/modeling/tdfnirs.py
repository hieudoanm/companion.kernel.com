"""A small TD-fNIRS transformer encoder scaffold.

The important difference from continuous-wave fNIRS encoders is that each source-detector token
can use all three time-domain moments at both wavelengths. This module is deliberately modest:
it establishes the input geometry and masking conventions before any large training run.
"""

from __future__ import annotations

import math

try:
    import torch
    from torch import nn
except ImportError as exc:  # pragma: no cover - exercised only without the torch extra
    raise ImportError(
        "the modeling module needs PyTorch; install with `uv sync --extra torch`"
    ) from exc


def sinusoidal_positions(length: int, width: int, device, dtype) -> torch.Tensor:
    """Sinusoidal positions for patch indices, shaped `(length, width)`."""
    if width % 2:
        raise ValueError("width must be even for sinusoidal positions")
    position = torch.arange(length, device=device, dtype=dtype)[:, None]
    scale = torch.exp(
        torch.arange(0, width, 2, device=device, dtype=dtype)
        * (-math.log(10_000.0) / width)
    )
    out = torch.zeros(length, width, device=device, dtype=dtype)
    out[:, 0::2] = torch.sin(position * scale)
    out[:, 1::2] = torch.cos(position * scale)
    return out


def fourier_features(positions: torch.Tensor, frequencies: torch.Tensor) -> torch.Tensor:
    """Fourier features of 3D positions.

    Args:
        positions: `(batch, token, 3)` positions in millimetres.
        frequencies: `(n_frequencies,)` frequency coefficients.

    Returns:
        `(batch, token, 6 * n_frequencies)` sine/cosine features.
    """
    if positions.ndim != 3 or positions.shape[-1] != 3:
        raise ValueError(f"positions must be (batch, token, 3), got {tuple(positions.shape)}")
    angles = positions[..., None] * frequencies.to(positions.device, positions.dtype)
    return torch.cat([torch.sin(angles).flatten(-2), torch.cos(angles).flatten(-2)], dim=-1)


class MomentPatchEmbedding(nn.Module):
    """Embed one source-detector pair and time patch as one token.

    Input values are `(batch, time, channel, wavelength, moment)`. A token covers
    `patch_samples` consecutive timepoints of one channel and therefore contains
    `patch_samples * wavelength * moment` scalar values.
    """

    def __init__(
        self,
        patch_samples: int = 10,
        wavelengths: int = 2,
        moments: int = 3,
        width: int = 256,
        position_frequencies: int = 8,
    ):
        super().__init__()
        if patch_samples < 1:
            raise ValueError("patch_samples must be positive")
        self.patch_samples = patch_samples
        self.wavelengths = wavelengths
        self.moments = moments
        self.input_width = patch_samples * wavelengths * moments
        self.input_projection = nn.Linear(self.input_width, width)
        self.position_projection = nn.Linear(position_frequencies * 6, width)
        self.register_buffer(
            "frequencies",
            2.0 ** torch.arange(position_frequencies, dtype=torch.float32) / 1000.0,
            persistent=False,
        )

    def forward(
        self,
        values: torch.Tensor,
        positions: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Return tokens shaped `(batch, channel * patch, width)` and their validity mask."""
        if values.ndim != 5:
            raise ValueError(
                "values must be (batch,time,channel,wavelength,moment), "
                f"got {values.shape}"
            )
        batch, time, channels, wavelengths, moments = values.shape
        if wavelengths != self.wavelengths or moments != self.moments:
            raise ValueError(
                f"expected {self.wavelengths} wavelengths and {self.moments} moments, "
                f"got {wavelengths} and {moments}"
            )
        usable = time - time % self.patch_samples
        if usable < self.patch_samples:
            raise ValueError("time is shorter than one patch")
        if usable != time:
            values = values[:, :usable]
        patches = usable // self.patch_samples
        # Move channel before time before reshaping; a direct reshape would mix
        # timepoints from different channels because input memory is time-major.
        x = values.permute(0, 2, 1, 3, 4).reshape(
            batch, channels, patches, self.patch_samples, wavelengths, moments
        )
        x = x.reshape(batch, channels, patches, self.input_width)
        tokens = self.input_projection(x)
        tokens = tokens + sinusoidal_positions(
            patches, tokens.shape[-1], tokens.device, tokens.dtype
        )[None, None, :, :]

        if positions.ndim == 2:
            positions = positions.unsqueeze(0).expand(batch, -1, -1)
        pos = self.position_projection(fourier_features(positions, self.frequencies))
        tokens = tokens + pos[:, :, None, :]

        # Flatten channel and patch dimensions in a deterministic order.
        tokens = tokens.reshape(batch, channels * patches, -1)
        valid = torch.ones(batch, channels * patches, dtype=torch.bool, device=values.device)
        return tokens, valid


class TDFNIRSEncoder(nn.Module):
    """Transformer encoder for TD-fNIRS moment patches.

    This is an encoder scaffold rather than a pretrained model. It can be used for linear-probe
    experiments, adapter training, or as the encoder inside a masked autoencoder.
    """

    def __init__(
        self,
        width: int = 256,
        depth: int = 4,
        heads: int = 8,
        patch_samples: int = 10,
        wavelengths: int = 2,
        moments: int = 3,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.embedding = MomentPatchEmbedding(
            patch_samples=patch_samples,
            wavelengths=wavelengths,
            moments=moments,
            width=width,
        )
        layer = nn.TransformerEncoderLayer(
            d_model=width,
            nhead=heads,
            dim_feedforward=width * 4,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(layer, num_layers=depth)
        self.norm = nn.LayerNorm(width)

    def forward(
        self,
        values: torch.Tensor,
        positions: torch.Tensor,
        observed_mask: torch.Tensor | None = None,
    ) -> dict[str, torch.Tensor]:
        """Encode a batch.

        Args:
            values: `(batch,time,channel,wavelength,moment)`.
            positions: `(channel,3)` or `(batch,channel,3)` source-detector midpoint positions.
            observed_mask: optional boolean array with values' shape. A token is valid when at
                least one scalar in its patch is observed.

        Returns:
            `tokens`: `(batch, token, width)`; `pooled`: mean over valid tokens;
            `valid_mask`: boolean `(batch, token)`.
        """
        tokens, valid = self.embedding(values, positions)
        if observed_mask is not None:
            batch, time, channels, wavelengths, moments = observed_mask.shape
            usable = time - time % self.embedding.patch_samples
            patches = usable // self.embedding.patch_samples
            mask = observed_mask[:, :usable].permute(0, 2, 1, 3, 4).reshape(
                batch, channels, patches, self.embedding.patch_samples, wavelengths, moments
            )
            valid = mask.any(dim=(3, 4, 5)).reshape(batch, channels * patches)
        encoded = self.encoder(tokens, src_key_padding_mask=~valid)
        encoded = self.norm(encoded)
        weights = valid[..., None].to(encoded.dtype)
        pooled = (encoded * weights).sum(dim=1) / weights.sum(dim=1).clamp_min(1.0)
        return {"tokens": encoded, "pooled": pooled, "valid_mask": valid}
