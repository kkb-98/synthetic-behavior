import random
import string


_BASE_DELAY = 80
_SHIFT_EXTRA = 40
_SPACE_EXTRA = 20
_TYPO_RATE = 0.03
_NEARBY_KEYS = {
    "a": "sqwz", "b": "vghn", "c": "xdfv", "d": "sfec", "e": "wrd",
    "f": "dgrc", "g": "fhtv", "h": "gjyn", "i": "uko", "j": "hkun",
    "k": "jlim", "l": "kop", "m": "njk", "n": "bhjm", "o": "ilp",
    "p": "ol", "q": "wa", "r": "eft", "s": "adwx", "t": "rgy",
    "u": "yhji", "v": "cfgb", "w": "qase", "x": "zsdc", "y": "thu",
    "z": "asx",
}


class KeyboardSimulator:
    def __init__(
        self,
        wpm: float = 60.0,
        typo_rate: float = _TYPO_RATE,
    ):
        self.base_delay = max(20, 12000 / (wpm * 5))
        self.typo_rate = typo_rate

    def generate_keystrokes(self, text: str) -> list[dict]:
        if not text:
            return []

        events = []
        i = 0
        while i < len(text):
            char = text[i]
            needs_shift = char.isupper() or char in '!@#$%^&*()_+{}|:"<>?'

            if random.random() < self.typo_rate and char.isalpha():
                wrong_key = self._nearby_key(char.lower())
                events.extend(self._key_events(wrong_key, False))
                events.append({"key": "Backspace", "type": "keydown", "delay_ms": round(random.gauss(60, 15))})
                events.append({"key": "Backspace", "type": "keyup", "delay_ms": round(random.gauss(30, 8))})

            events.extend(self._key_events(char, needs_shift))
            i += 1

        return events

    def _key_events(self, char: str, shift: bool) -> list[dict]:
        events = []
        delay = max(10, random.gauss(self.base_delay, self.base_delay * 0.3))

        if shift:
            events.append({"key": "Shift", "type": "keydown", "delay_ms": round(random.gauss(_SHIFT_EXTRA, 10))})

        events.append({"key": char, "type": "keydown", "delay_ms": round(delay)})
        events.append({"key": char, "type": "keyup", "delay_ms": round(random.gauss(20, 5))})

        if shift:
            events.append({"key": "Shift", "type": "keyup", "delay_ms": round(random.gauss(15, 5))})

        if char == " ":
            events[-1]["delay_ms"] += round(random.gauss(_SPACE_EXTRA, 10))

        return events

    def _nearby_key(self, char: str) -> str:
        neighbors = _NEARBY_KEYS.get(char, "")
        if neighbors:
            return random.choice(neighbors)
        return random.choice(string.ascii_lowercase)
