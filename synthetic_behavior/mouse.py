import math
import random

import numpy as np


FITTS_A = 50
FITTS_B = 150


class MouseSimulator:

    def __init__(
        self,
        jitter_px: float = 1.5,
        overshoot_prob: float = 0.3,
        speed_factor: float = 1.2,
    ):
        self.jitter_px = jitter_px
        self.overshoot_prob = overshoot_prob
        self.speed_factor = speed_factor

    def generate_path(
        self,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        target_width: float = 20.0,
    ) -> list[tuple[float, float, float]]:
        distance = math.hypot(end_x - start_x, end_y - start_y)
        if distance < 1:
            return [(end_x, end_y, random.gauss(5, 2))]

        total_time_ms = self._fitts_time(distance, target_width)

        num_points = max(5, int(distance / 8))
        num_points = min(num_points, 120)

        ctrl1 = self._control_point(start_x, start_y, end_x, end_y, 0.25, 0.3)
        ctrl2 = self._control_point(start_x, start_y, end_x, end_y, 0.75, 0.2)

        overshoot = random.random() < self.overshoot_prob
        if overshoot:
            overshoot_dist = random.gauss(0, max(3, distance * 0.03))
            angle = math.atan2(end_y - start_y, end_x - start_x)
            target_x = end_x + math.cos(angle) * overshoot_dist
            target_y = end_y + math.sin(angle) * overshoot_dist
        else:
            target_x, target_y = end_x, end_y

        t_values = np.linspace(0, 1, num_points)
        points = []

        for i, t in enumerate(t_values):
            x, y = self._cubic_bezier(
                t, start_x, start_y, ctrl1[0], ctrl1[1],
                ctrl2[0], ctrl2[1], target_x, target_y
            )
            x += random.gauss(0, self.jitter_px)
            y += random.gauss(0, self.jitter_px)

            delay = self._minimum_jerk_delay(t, total_time_ms, num_points)

            points.append((round(x, 2), round(y, 2), round(max(1, delay), 2)))

        if overshoot:
            correction_steps = random.randint(2, 4)
            correction_time = total_time_ms * 0.15
            for i in range(1, correction_steps + 1):
                frac = i / correction_steps
                cx = target_x + (end_x - target_x) * frac
                cy = target_y + (end_y - target_y) * frac
                cx += random.gauss(0, self.jitter_px * 0.5)
                cy += random.gauss(0, self.jitter_px * 0.5)
                delay = correction_time / correction_steps + random.gauss(0, 3)
                points.append((round(cx, 2), round(cy, 2), round(max(1, delay), 2)))

        return points

    def click_offset(self, target_width: float = 20.0, target_height: float = 20.0) -> tuple[float, float]:
        sigma_x = target_width * 0.15
        sigma_y = target_height * 0.15
        return (random.gauss(0, sigma_x), random.gauss(0, sigma_y))

    def hover_delay(self) -> float:
        return max(30, random.gauss(80, 30))

    def _fitts_time(self, distance: float, target_width: float) -> float:
        index_of_difficulty = math.log2(distance / target_width + 1)
        time_ms = FITTS_A + FITTS_B * index_of_difficulty
        return time_ms / self.speed_factor

    def _minimum_jerk_delay(self, t: float, total_time_ms: float, num_points: int) -> float:
        velocity = 30 * t**2 - 60 * t**3 + 30 * t**4
        velocity = max(velocity, 0.01)

        avg_delay = total_time_ms / num_points
        delay = avg_delay / (velocity * 5 + 0.2)

        delay = max(2, min(delay, avg_delay * 4))
        delay += random.gauss(0, delay * 0.15)
        return delay

    def _control_point(
        self, x1: float, y1: float, x2: float, y2: float,
        t_along: float, spread: float,
    ) -> tuple[float, float]:
        mx = x1 + (x2 - x1) * t_along
        my = y1 + (y2 - y1) * t_along
        dist = math.hypot(x2 - x1, y2 - y1)
        offset = dist * spread
        angle = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
        mx += math.cos(angle) * random.gauss(0, offset)
        my += math.sin(angle) * random.gauss(0, offset)
        return mx, my

    def _cubic_bezier(
        self, t: float,
        x0: float, y0: float, x1: float, y1: float,
        x2: float, y2: float, x3: float, y3: float,
    ) -> tuple[float, float]:
        u = 1 - t
        x = u**3*x0 + 3*u**2*t*x1 + 3*u*t**2*x2 + t**3*x3
        y = u**3*y0 + 3*u**2*t*y1 + 3*u*t**2*y2 + t**3*y3
        return x, y
