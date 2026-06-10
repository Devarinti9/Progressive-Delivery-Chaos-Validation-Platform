from __future__ import annotations
from collections import Counter
from threading import Lock

class MetricStore:
    def __init__(self):
        self._lock = Lock()
        self._counters = Counter()

    def inc(self, name: str, value: int = 1):
        with self._lock:
            self._counters[name] += value

    def render(self) -> str:
        with self._lock:
            items = sorted(self._counters.items())
        lines = [
            "# HELP progressive_delivery_events_total Platform event counters",
            "# TYPE progressive_delivery_events_total counter",
        ]
        lines.extend(
            f'progressive_delivery_events_total{{event="{name}"}} {value}'
            for name, value in items
        )
        return "\n".join(lines) + "\n"

metrics = MetricStore()
