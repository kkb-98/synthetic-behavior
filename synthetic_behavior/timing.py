import random


class TimingEngine:
    @staticmethod
    def wait_human(min_ms: float = 500, max_ms: float = 2000) -> float:
        mean = (min_ms + max_ms) / 2
        sigma = (max_ms - min_ms) / 4
        wait = random.gauss(mean, sigma)
        return max(min_ms, min(max_ms, wait))

    @staticmethod
    def page_read_time(content_length: int) -> float:
        words = content_length / 5
        minutes = words / 250
        base_ms = minutes * 60 * 1000
        return max(1000, base_ms + random.gauss(0, base_ms * 0.2))

    @staticmethod
    def click_delay() -> float:
        return max(30, random.gauss(150, 50))
