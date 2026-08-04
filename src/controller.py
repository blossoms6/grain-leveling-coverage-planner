"""Adaptive speed and blade-height controller for the synthetic surface."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class LevelingResult:
    final_surface: np.ndarray
    coverage_mask: np.ndarray
    speeds: np.ndarray
    blade_pitch_deg: np.ndarray
    target_height: float


class LevelingController:
    def __init__(
        self,
        blade_width_cells: int = 5,
        min_speed_mps: float = 0.12,
        max_speed_mps: float = 0.42,
        leveling_gain: float = 0.34,
    ):
        self.blade_width_cells = int(blade_width_cells)
        self.min_speed_mps = float(min_speed_mps)
        self.max_speed_mps = float(max_speed_mps)
        self.leveling_gain = float(leveling_gain)

    def run(self, initial_surface: np.ndarray, path: np.ndarray) -> LevelingResult:
        surface = np.asarray(initial_surface, dtype=float).copy()
        coverage = np.zeros_like(surface, dtype=bool)
        target = float(np.median(surface))
        radius = max(1, self.blade_width_cells // 2)
        speeds = []
        pitches = []

        for x_value, y_value in np.asarray(path, dtype=float):
            x, y = int(round(x_value)), int(round(y_value))
            x0, x1 = max(0, x - 1), min(surface.shape[1], x + 2)
            y0, y1 = max(0, y - radius), min(surface.shape[0], y + radius + 1)
            local = surface[y0:y1, x0:x1]
            local_mean = float(local.mean())
            gradient_y, gradient_x = np.gradient(local)
            local_slope = float(np.sqrt(gradient_x**2 + gradient_y**2).mean())
            deviation = local_mean - target

            complexity = min(1.0, 8.0 * local_slope + 2.2 * abs(deviation))
            speed = self.max_speed_mps - complexity * (
                self.max_speed_mps - self.min_speed_mps
            )
            speed = float(np.clip(speed, self.min_speed_mps, self.max_speed_mps))
            pitch = float(np.degrees(np.arctan2(deviation, 0.32)))
            pitch = float(np.clip(pitch, -18.0, 18.0))

            transverse = np.arange(y0, y1) - y
            weights_y = np.maximum(0.2, 1.0 - np.abs(transverse) / (radius + 1.0))
            weights = weights_y[:, None] * np.ones((1, x1 - x0))
            correction = self.leveling_gain * weights * (target - local)
            surface[y0:y1, x0:x1] = local + correction
            coverage[y0:y1, x0:x1] = True
            speeds.append(speed)
            pitches.append(pitch)

        return LevelingResult(
            final_surface=surface,
            coverage_mask=coverage,
            speeds=np.asarray(speeds),
            blade_pitch_deg=np.asarray(pitches),
            target_height=target,
        )
