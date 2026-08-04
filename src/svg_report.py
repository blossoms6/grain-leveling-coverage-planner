"""SVG summary for coverage planning and leveling results."""

from __future__ import annotations

from html import escape
from pathlib import Path

import numpy as np


def _colour(value: float) -> str:
    v = float(np.clip(value, 0.0, 1.0))
    r = int(38 + 192 * v)
    g = int(104 + 92 * (1.0 - abs(2.0 * v - 1.0)))
    b = int(190 - 128 * v)
    return f"#{r:02x}{g:02x}{b:02x}"


def _heatmap(field: np.ndarray, x0: int, y0: int, width: int, height: int, lo: float, hi: float) -> str:
    rows, cols = field.shape
    cell_w, cell_h = width / cols, height / rows
    parts = []
    for row in range(rows):
        for col in range(cols):
            value = (float(field[row, col]) - lo) / (hi - lo + 1e-12)
            parts.append(
                f'<rect x="{x0 + col * cell_w:.2f}" y="{y0 + row * cell_h:.2f}" '
                f'width="{cell_w + 0.15:.2f}" height="{cell_h + 0.15:.2f}" fill="{_colour(value)}"/>'
            )
    return "".join(parts)


def write_report(
    path: str | Path,
    initial: np.ndarray,
    final: np.ndarray,
    coverage_path: np.ndarray,
    metrics: dict[str, str],
) -> None:
    lo, hi = float(min(initial.min(), final.min())), float(max(initial.max(), final.max()))
    panel_w, panel_h = 440, 285
    path_points = " ".join(
        f"{565 + p[0] / (initial.shape[1] - 1) * panel_w:.1f},"
        f"{105 + p[1] / (initial.shape[0] - 1) * panel_h:.1f}"
        for p in coverage_path[::3]
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="520" viewBox="0 0 1120 520">',
        '<rect width="1120" height="520" fill="#f7f9fc"/>',
        '<text x="40" y="48" font-family="Arial,sans-serif" font-size="25" font-weight="700" fill="#17365d">Synthetic grain-leveling coverage planner</text>',
        '<text x="40" y="86" font-family="Arial,sans-serif" font-size="17" fill="#334155">Initial height map</text>',
        '<text x="565" y="86" font-family="Arial,sans-serif" font-size="17" fill="#334155">Leveled surface and coverage path</text>',
        _heatmap(initial, 40, 105, panel_w, panel_h, lo, hi),
        _heatmap(final, 565, 105, panel_w, panel_h, lo, hi),
        f'<polyline points="{path_points}" fill="none" stroke="#f7f9fc" stroke-width="2.5" opacity="0.85"/>',
    ]
    x = 40
    for label, value in metrics.items():
        parts.extend(
            [
                f'<text x="{x}" y="435" font-family="Arial,sans-serif" font-size="14" fill="#64748b">{escape(label)}</text>',
                f'<text x="{x}" y="466" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="#17365d">{escape(value)}</text>',
            ]
        )
        x += 255
    parts.append('</svg>')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(parts), encoding="utf-8")

