"""Run the synthetic height-map coverage and leveling demo."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .controller import LevelingController
from .planner import boustrophedon_path, path_length
from .svg_report import write_report
from .terrain import generate_grain_surface, roughness


def run_demo(output_dir: str | Path = "assets") -> dict[str, float]:
    initial = generate_grain_surface()
    blade_width = 5
    path = boustrophedon_path(
        width=initial.shape[1], height=initial.shape[0], blade_width_cells=blade_width
    )
    controller = LevelingController(blade_width_cells=blade_width)
    result = controller.run(initial, path)
    before = roughness(initial, result.target_height)
    after = roughness(result.final_surface, result.target_height)
    metrics = {
        "coverage_ratio": float(result.coverage_mask.mean()),
        "roughness_before_m": before,
        "roughness_after_m": after,
        "roughness_reduction": float(1.0 - after / before),
        "path_length_m": path_length(path),
        "mean_speed_mps": float(result.speeds.mean()),
        "max_blade_pitch_deg": float(np.max(np.abs(result.blade_pitch_deg))),
    }
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_report(
        output / "coverage.svg",
        initial,
        result.final_surface,
        path,
        {
            "Coverage": f"{metrics['coverage_ratio'] * 100:.2f}%",
            "RMS before": f"{before * 100:.2f} cm",
            "RMS after": f"{after * 100:.2f} cm",
            "Reduction": f"{metrics['roughness_reduction'] * 100:.1f}%",
        },
    )
    return metrics


if __name__ == "__main__":
    print(json.dumps(run_demo(), ensure_ascii=False, indent=2))

