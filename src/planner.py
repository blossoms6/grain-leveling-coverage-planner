"""Boustrophedon coverage path generation on a rectangular height map."""

from __future__ import annotations

import numpy as np


def boustrophedon_path(
    width: int,
    height: int,
    blade_width_cells: int = 5,
    margin: int = 1,
) -> np.ndarray:
    """Return [x, y] grid coordinates for alternating full-width sweeps."""
    if width <= 2 * margin or height <= 2 * margin:
        raise ValueError("Map is too small for the requested margin")
    spacing = max(1, int(blade_width_cells) - 1)
    rows = list(range(margin, height - margin, spacing))
    if rows[-1] != height - margin - 1:
        rows.append(height - margin - 1)
    segments = []
    for index, row in enumerate(rows):
        xs = np.arange(margin, width - margin)
        if index % 2:
            xs = xs[::-1]
        ys = np.full_like(xs, row)
        segment = np.column_stack([xs, ys])
        if segments:
            previous = segments[-1][-1]
            connector_y = np.arange(previous[1], row + np.sign(row - previous[1]), np.sign(row - previous[1]))
            connector = np.column_stack([np.full_like(connector_y, previous[0]), connector_y])
            segments.append(connector[1:])
        segments.append(segment)
    return np.concatenate(segments, axis=0).astype(float)


def path_length(path: np.ndarray, cell_size_m: float = 0.10) -> float:
    points = np.asarray(path, dtype=float)
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum() * cell_size_m)

