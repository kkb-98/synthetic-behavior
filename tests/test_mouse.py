import pytest
import numpy as np
from synthetic_behavior.mouse import MouseSimulator, FITTS_A, FITTS_B
import math


class TestMouseSimulator:
    def setup_method(self):
        self.mouse = MouseSimulator()

    def test_generate_path_returns_points(self):
        path = self.mouse.generate_path(0, 0, 500, 300)
        assert len(path) > 2
        assert path[0][0] == pytest.approx(0, abs=5)
        assert path[0][1] == pytest.approx(0, abs=5)
        assert path[-1][0] == pytest.approx(500, abs=10)
        assert path[-1][1] == pytest.approx(300, abs=10)

    def test_path_is_curved(self):
        path = self.mouse.generate_path(0, 0, 500, 300)
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]
        mid_idx = len(path) // 2
        deviation = abs(xs[mid_idx] - 250) + abs(ys[mid_idx] - 150)
        assert deviation > 5, "Path too straight"

    def test_path_has_jitter(self):
        path = self.mouse.generate_path(0, 0, 500, 300)
        deltas = []
        for i in range(1, len(path)):
            dx = path[i][0] - path[i-1][0]
            deltas.append(dx)
        assert np.std(deltas) > 0.1, "No jitter detected"

    def test_path_includes_timing(self):
        path = self.mouse.generate_path(0, 0, 500, 300)
        for point in path:
            assert len(point) == 3
            assert point[2] > 0

    def test_short_distance_fewer_points(self):
        short = self.mouse.generate_path(100, 100, 110, 105)
        long = self.mouse.generate_path(0, 0, 800, 600)
        assert len(short) < len(long)

    def test_overshoot_exists(self):
        overshoot_count = 0
        for _ in range(30):
            path = self.mouse.generate_path(0, 0, 500, 300)
            xs = [p[0] for p in path]
            if max(xs) > xs[-1] + 3:
                overshoot_count += 1
        assert overshoot_count > 0, "No overshoot in 30 trials"

    def test_bell_shaped_velocity(self):
        path = self.mouse.generate_path(0, 0, 500, 300)
        delays = [p[2] for p in path]
        n = len(delays)
        if n >= 6:
            first_sixth = np.mean(delays[:n//6])
            middle_sixth = np.mean(delays[n//3:2*n//3])
            assert middle_sixth < first_sixth * 2.0

    def test_fitts_law_timing(self):
        short_path = self.mouse.generate_path(0, 0, 50, 50)
        long_path = self.mouse.generate_path(0, 0, 500, 500)
        short_time = sum(p[2] for p in short_path)
        long_time = sum(p[2] for p in long_path)
        assert long_time > short_time

    def test_click_offset(self):
        offsets = [self.mouse.click_offset(40, 40) for _ in range(100)]
        xs = [o[0] for o in offsets]
        ys = [o[1] for o in offsets]
        assert abs(np.mean(xs)) < 5
        assert np.std(xs) > 1

    def test_hover_delay(self):
        delays = [self.mouse.hover_delay() for _ in range(50)]
        assert all(d > 0 for d in delays)
        mean_delay = np.mean(delays)
        assert 30 < mean_delay < 200
