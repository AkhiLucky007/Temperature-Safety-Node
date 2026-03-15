"""
Stats Engine
Maintains rolling average, running min, and running max
"""
from collections import deque


class StatsEngine:
    """Computes live avg / min / max over a rolling window"""

    def __init__(self, window=120):
        """
        Args:
            window: number of samples for rolling average (default 120 = 1 min @ 0.5s)
        """
        self._window = deque(maxlen=window)
        self._all    = []          # for global min/max

    def update(self, value: float):
        self._window.append(value)
        self._all.append(value)

    @property
    def average(self) -> float:
        if not self._window:
            return 0.0
        return round(sum(self._window) / len(self._window), 1)

    @property
    def minimum(self) -> float:
        if not self._all:
            return 0.0
        return round(min(self._all), 1)

    @property
    def maximum(self) -> float:
        if not self._all:
            return 0.0
        return round(max(self._all), 1)

    def reset(self):
        self._window.clear()
        self._all.clear()
