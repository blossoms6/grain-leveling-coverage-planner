import unittest

import numpy as np

from src.controller import LevelingController
from src.planner import boustrophedon_path
from src.terrain import generate_grain_surface, roughness


class CoveragePlannerTests(unittest.TestCase):
    def test_rows_alternate_direction(self):
        path = boustrophedon_path(20, 14, blade_width_cells=5)
        horizontal = np.diff(path, axis=0)
        self.assertTrue(np.any(horizontal[:, 0] > 0))
        self.assertTrue(np.any(horizontal[:, 0] < 0))
        self.assertTrue(np.all(path[:, 0] >= 1))
        self.assertTrue(np.all(path[:, 0] <= 18))

    def test_leveling_improves_surface(self):
        initial = generate_grain_surface(width=40, height=28, seed=4)
        path = boustrophedon_path(40, 28, blade_width_cells=5)
        result = LevelingController(blade_width_cells=5).run(initial, path)
        before = roughness(initial, result.target_height)
        after = roughness(result.final_surface, result.target_height)
        self.assertGreater(result.coverage_mask.mean(), 0.97)
        self.assertLess(after, before * 0.65)

    def test_controller_respects_speed_limits(self):
        initial = generate_grain_surface(width=30, height=20)
        path = boustrophedon_path(30, 20, blade_width_cells=5)
        controller = LevelingController(blade_width_cells=5, min_speed_mps=0.1, max_speed_mps=0.4)
        result = controller.run(initial, path)
        self.assertGreaterEqual(result.speeds.min(), 0.1)
        self.assertLessEqual(result.speeds.max(), 0.4)
        self.assertLessEqual(np.max(np.abs(result.blade_pitch_deg)), 18.0)


if __name__ == "__main__":
    unittest.main()

