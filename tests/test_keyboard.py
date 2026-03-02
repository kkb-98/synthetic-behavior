import pytest
import numpy as np
from synthetic_behavior.keyboard import KeyboardSimulator


class TestKeyboardSimulator:
    def setup_method(self):
        self.kb = KeyboardSimulator()

    def test_generate_keystrokes(self):
        events = self.kb.generate_keystrokes("hello")
        assert len(events) >= 5
        for event in events:
            assert "key" in event
            assert "delay_ms" in event
            assert "type" in event

    def test_timing_varies(self):
        events = self.kb.generate_keystrokes("hello world")
        delays = [e["delay_ms"] for e in events if e["delay_ms"] > 0]
        assert np.std(delays) > 5, "Timing too uniform"

    def test_occasional_typo(self):
        typo_count = 0
        for _ in range(50):
            events = self.kb.generate_keystrokes("testing this string")
            keys = [e["key"] for e in events]
            if "Backspace" in keys:
                typo_count += 1
        assert typo_count > 0, "No typos in 50 trials"

    def test_shift_for_uppercase(self):
        events = self.kb.generate_keystrokes("Hello")
        shift_down = any(e["key"] == "Shift" and e["type"] == "keydown" for e in events)
        assert shift_down

    def test_empty_string(self):
        events = self.kb.generate_keystrokes("")
        assert events == []
