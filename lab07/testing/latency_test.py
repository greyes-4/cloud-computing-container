#!/usr/bin/env python3
"""Measure HTTP response-time SLI against a 120 ms SLO."""

import argparse
import statistics
import time
import urllib.request
import urllib.error

parser = argparse.ArgumentParser()
parser.add_argument("url", help="Full HTTP URL to test")
parser.add_argument("--requests", type=int, default=20)
parser.add_argument("--slo-ms", type=float, default=120)
args = parser.parse_args()

latencies = []
successes = 0

for i in range(args.requests):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(args.url, timeout=30) as response:
            response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except Exception as error:
        status = 0
        print(f"Request {i+1}: ERROR {error}")

    elapsed_ms = (time.perf_counter() - start) * 1000

    if status == 200:
        successes += 1
        latencies.append(elapsed_ms)

    print(f"Request {i+1}: HTTP {status}, {elapsed_ms:.2f} ms")

print("\n=== Performance Results ===")
print(f"Successful requests: {successes}/{args.requests}")

if latencies:
    print(f"Average response time: {statistics.mean(latencies):.2f} ms")
    print(f"Median response time: {statistics.median(latencies):.2f} ms")
    print(f"Maximum response time: {max(latencies):.2f} ms")

    within_slo = sum(t <= args.slo_ms for t in latencies)
    print(f"Responses within {args.slo_ms:.0f} ms: {within_slo}/{len(latencies)}")
    print(f"SLO compliance among successful requests: {100 * within_slo / len(latencies):.1f}%")
