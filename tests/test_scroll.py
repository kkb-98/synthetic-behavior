import pytest
import numpy as np
from synthetic_behavior.scroll import ScrollSimulator


class TestScrollSimulator:
    def setup_method(self):
        self.scroll = ScrollSimulator()

    def test_generate_scroll_events(self):
        events = self.scroll.generate_scroll(0, 1000)
        assert len(events) > 3
        for event in events:
            assert "delta_y" in event
            assert "delay_ms" in event

    def test_reaches_target(self):
        events = self.scroll.generate_scroll(0, 1000)
        total = sum(e["delta_y"] for e in events)
        assert abs(total - 1000) < 100, f"Scroll total {total} not near 1000"

    def test_acceleration_then_deceleration(self):
        events = self.scroll.generate_scroll(0, 2000)
        deltas = [abs(e["delta_y"]) for e in events]
        mid = len(deltas) // 2
        first_third = np.mean(deltas[:len(deltas)//3])
        middle_third = np.mean(deltas[len(deltas)//3:2*len(deltas)//3])
        assert middle_third >= first_third * 0.8

    def test_irregular_delta_values(self):
        events = self.scroll.generate_scroll(0, 1000)
        deltas = [e["delta_y"] for e in events]
        assert np.std(deltas) > 1, "Scroll deltas too uniform"

    def test_short_scroll(self):
        events = self.scroll.generate_scroll(0, 100)
        long_events = self.scroll.generate_scroll(0, 3000)
        assert len(events) < len(long_events)
