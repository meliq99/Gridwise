import csv
import statistics
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List

_LATENCY_CSV_HEADERS = [
    "timestamp",
    "simulation_id",
    "num_devices",
    "consumption_value",
    "unit",
    "db_fetch_ms",
    "algorithm_total_ms",
    "mqtt_publish_ms",
    "total_cycle_ms",
    "per_device_algorithm_ms",
]


def latency_csv_path() -> Path:
    """CSV next to the FastAPI app package (`app/latency_metrics.csv`)."""
    return Path(__file__).resolve().parent.parent / "latency_metrics.csv"


@dataclass
class LatencyRecord:
    timestamp: float            # Real Unix time when the cycle completed (seconds)
    simulation_id: str
    num_devices: int
    consumption_value: float
    unit: str
    db_fetch_ms: float          # Time to fetch simulation + devices from DB
    algorithm_total_ms: float   # Total time running all device algorithms
    mqtt_publish_ms: float      # Time for mqtt_service.publish() call
    total_cycle_ms: float       # Full publish_messages iteration wall time
    # Per-device algorithm times (serialized as semicolon-separated ms values)
    per_device_algorithm_ms: str = ""


class LatencyTracker:
    """
    In-memory store for publish-cycle latency measurements.
    Thread-safe for concurrent read/write from asyncio tasks.
    Keeps up to max_records entries (oldest discarded when full).
    """

    def __init__(self, max_records: int = 5000):
        self._records: List[LatencyRecord] = []
        self.max_records = max_records
        self._file_lock = threading.Lock()

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def _append_csv_row(self, record: LatencyRecord) -> None:
        path = latency_csv_path()
        with self._file_lock:
            write_header = not path.exists() or path.stat().st_size == 0
            with path.open("a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if write_header:
                    writer.writerow(_LATENCY_CSV_HEADERS)
                writer.writerow([
                    record.timestamp,
                    record.simulation_id,
                    record.num_devices,
                    round(record.consumption_value, 6),
                    record.unit,
                    round(record.db_fetch_ms, 3),
                    round(record.algorithm_total_ms, 3),
                    round(record.mqtt_publish_ms, 3),
                    round(record.total_cycle_ms, 3),
                    record.per_device_algorithm_ms,
                ])

    def add(self, record: LatencyRecord) -> None:
        self._records.append(record)
        if len(self._records) > self.max_records:
            self._records.pop(0)
        self._append_csv_row(record)

    def clear(self) -> None:
        self._records.clear()
        path = latency_csv_path()
        with self._file_lock:
            if path.exists():
                path.unlink()

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def records(self) -> List[LatencyRecord]:
        return list(self._records)

    def summary(self) -> dict:
        """Return basic statistics (ms) over all stored records."""
        if not self._records:
            return {"count": 0}

        def _stats(values: List[float]) -> dict:
            if not values:
                return {}
            return {
                "min_ms": round(min(values), 3),
                "max_ms": round(max(values), 3),
                "avg_ms": round(statistics.mean(values), 3),
                "median_ms": round(statistics.median(values), 3),
                "p95_ms": round(_percentile(values, 95), 3),
                "p99_ms": round(_percentile(values, 99), 3),
            }

        total   = [r.total_cycle_ms       for r in self._records]
        db      = [r.db_fetch_ms          for r in self._records]
        algo    = [r.algorithm_total_ms   for r in self._records]
        mqtt    = [r.mqtt_publish_ms      for r in self._records]

        return {
            "count": len(self._records),
            "total_cycle": _stats(total),
            "db_fetch": _stats(db),
            "algorithm": _stats(algo),
            "mqtt_publish": _stats(mqtt),
        }

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _percentile(data: List[float], pct: float) -> float:
    sorted_data = sorted(data)
    n = len(sorted_data)
    idx = (pct / 100) * (n - 1)
    lower = int(idx)
    upper = lower + 1
    if upper >= n:
        return sorted_data[-1]
    frac = idx - lower
    return sorted_data[lower] + frac * (sorted_data[upper] - sorted_data[lower])


def ms_since(t0: float) -> float:
    """Milliseconds elapsed since t0 (from time.perf_counter())."""
    return (time.perf_counter() - t0) * 1000.0


# ------------------------------------------------------------------
# Singleton
# ------------------------------------------------------------------

latency_tracker = LatencyTracker()
