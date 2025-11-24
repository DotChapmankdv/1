"""
Simple polling tool to track live and cumulative viewers from a livestream service.

The script repeatedly calls an HTTP endpoint that is expected to return JSON data
with at least a ``viewer_count`` field and (optionally) ``cumulative_viewers``.
If the API does not provide ``cumulative_viewers``, the script will track the
highest ``viewer_count`` observed as a best-effort approximation of a cumulative
unique viewer count.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import time
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, Optional

import requests


@dataclass
class ViewerSample:
    """Represents a single poll response."""

    timestamp: dt.datetime
    live_viewers: int
    cumulative_viewers: int

    def to_row(self) -> Iterable[str]:
        return [
            self.timestamp.isoformat(timespec="seconds"),
            str(self.live_viewers),
            str(self.cumulative_viewers),
        ]


class CumulativeViewerMonitor:
    """Periodically polls an API endpoint to track viewer metrics."""

    def __init__(self, fetcher: Callable[[], Dict[str, int]]):
        self._fetcher = fetcher
        self._max_viewers = 0

    def poll_once(self) -> ViewerSample:
        """Poll the endpoint and return a ``ViewerSample``.

        The ``fetcher`` function should return a mapping that includes
        ``viewer_count`` and optionally ``cumulative_viewers``.
        """

        payload = self._fetcher()
        live_viewers = int(payload.get("viewer_count", 0))

        if "cumulative_viewers" in payload:
            cumulative = int(payload["cumulative_viewers"])
        else:
            self._max_viewers = max(self._max_viewers, live_viewers)
            cumulative = self._max_viewers

        return ViewerSample(
            timestamp=dt.datetime.now(),
            live_viewers=live_viewers,
            cumulative_viewers=cumulative,
        )

    def run(self, duration_seconds: int, sample_interval: int) -> Iterable[ViewerSample]:
        """Generate viewer samples for the requested duration."""

        end_time = time.time() + duration_seconds
        while time.time() <= end_time:
            yield self.poll_once()
            time.sleep(sample_interval)


def build_fetcher(endpoint: str, timeout: int) -> Callable[[], Dict[str, int]]:
    """Create a fetcher that retrieves JSON metrics from an HTTP endpoint."""

    def fetch() -> Dict[str, int]:
        response = requests.get(endpoint, timeout=timeout)
        response.raise_for_status()
        return response.json()

    return fetch


def write_samples(samples: Iterable[ViewerSample], output_path: str) -> None:
    """Write samples to a CSV file."""

    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["timestamp", "live_viewers", "cumulative_viewers"])
        for sample in samples:
            writer.writerow(sample.to_row())


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Monitor live viewer metrics from an API endpoint.")
    parser.add_argument("endpoint", help="HTTP endpoint returning JSON with viewer_count and optional cumulative_viewers")
    parser.add_argument("--duration", type=int, default=60, help="Monitoring duration in seconds (default: 60)")
    parser.add_argument("--interval", type=int, default=5, help="Polling interval in seconds (default: 5)")
    parser.add_argument("--timeout", type=int, default=5, help="HTTP request timeout in seconds (default: 5)")
    parser.add_argument("--output", default="viewer_metrics.csv", help="Path to write the CSV metrics (default: viewer_metrics.csv)")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> None:
    args = parse_args(argv)
    fetcher = build_fetcher(args.endpoint, timeout=args.timeout)
    monitor = CumulativeViewerMonitor(fetcher)
    samples = monitor.run(duration_seconds=args.duration, sample_interval=args.interval)
    write_samples(samples, args.output)


if __name__ == "__main__":
    main()
