"""Deterministic synthetic grain-pile height maps."""

from __future__ import annotations

import numpy as np


def generate_grain_surface(width: int = 64, height: int = 42, seed: int = 19) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = np.linspace(-1.0, 1.0, width)
    y = np.linspace(-0.7, 0.7, height)
    xx, yy = np.meshgrid(x, y)
    surface = np.full_like(xx, 0.52)
    mounds = [
        (-0.48, -0.22, 0.48, 0.18, 0.22),
        (0.32, 0.18, 0.40, 0.25, 0.26),
        (0.58, -0.28, 0.22, 0.12, 0.14),
        (-0.05, 0.36, 0.18, 0.20, 0.11),
    ]
    for cx, cy, amplitude, sx, sy in mounds:
        surface += amplitude * np.exp(-((xx - cx) ** 2 / sx + (yy - cy) ** 2 / sy))
    surface += 0.025 * np.sin(4.0 * xx + 1.5 * yy)
    surface += rng.normal(0.0, 0.006, size=surface.shape)
    return surface


def roughness(surface: np.ndarray, target: float | None = None) -> float:
    values = np.asarray(surface, dtype=float)
    level = float(np.median(values) if target is None else target)
    return float(np.sqrt(np.mean((values - level) ** 2)))

