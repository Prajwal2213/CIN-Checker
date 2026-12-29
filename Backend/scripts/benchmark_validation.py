"""Measure warm 100-item validation requests against a running API."""

import argparse
import math
import statistics
import time

import httpx


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8001/api/v1")
    parser.add_argument("--runs", type=int, default=20)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    identifiers = [f"U12345MH2020PTC{number:06d}" for number in range(1, 101)]
    times = []
    with httpx.Client(base_url=args.base_url, timeout=10) as client:
        for index in range(args.runs + 3):
            start = time.perf_counter()
            response = client.post("/validate/bulk", json={"identifiers": identifiers})
            elapsed = (time.perf_counter() - start) * 1000
            response.raise_for_status()
            summary = response.json()["data"]["summary"]
            if summary["total"] != 100 or summary["valid"] != 100:
                raise RuntimeError("Unexpected validation summary")
            if index >= 3:
                times.append(elapsed)
    p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1]
    print(f"100 items, {len(times)} warm requests: median {statistics.median(times):.1f} ms, p95 {p95:.1f} ms, max {max(times):.1f} ms")
    print(f"p95 target <300 ms: {'PASS' if p95 < 300 else 'FAIL'}")
    print(f"All requests <1000 ms: {'PASS' if max(times) < 1000 else 'FAIL'}")
    if p95 >= 300 or max(times) >= 1000:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
