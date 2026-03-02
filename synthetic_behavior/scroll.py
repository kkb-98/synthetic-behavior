import math
import random

import numpy as np


class ScrollSimulator:
    def __init__(self, speed: float = 1.0):
        self.speed = speed

    def generate_scroll(
        self, start_y: float, target_y: float
    ) -> list[dict]:
        distance = target_y - start_y
        if abs(distance) < 1:
            return []

        direction = 1 if distance > 0 else -1
        abs_distance = abs(distance)

        num_steps = max(5, int(abs_distance / (50 * self.speed)))
        num_steps = min(num_steps, 100)

        t_values = np.linspace(0, 1, num_steps)
        eased = np.where(
            t_values < 0.5,
            4 * t_values ** 3,
            1 - (-2 * t_values + 2) ** 3 / 2,
        )

        cumulative = eased * abs_distance
        deltas = np.diff(cumulative, prepend=0)

        events = []
        for delta in deltas:
            noisy_delta = delta + random.gauss(0, max(1, delta * 0.15))
            noisy_delta = max(1, noisy_delta) * direction

            base_delay = max(10, 30 / self.speed)
            delay = base_delay + random.gauss(0, 5)

            events.append({
                "delta_y": round(noisy_delta, 1),
                "delay_ms": round(max(5, delay), 1),
            })

        if abs_distance > 500 and random.random() < 0.3:
            pause_idx = random.randint(len(events) // 3, 2 * len(events) // 3)
            events.insert(pause_idx, {
                "delta_y": 0,
                "delay_ms": round(random.gauss(500, 150)),
            })

        return events
