"""
benchmark.py

Generates a synthetic CSV (if not present) and benchmarks:
- builtin csv.reader vs CustomCSVReader (read speed)
- builtin csv.writer vs CustomCSVWriter (write speed)

Adjust N_ROWS and W_ROWS for quicker tests or full benchmark.
"""

import csv
import os
import random
import time
from custom_reader import CustomCSVReader
from custom_writer import CustomCSVWriter

RND = random.Random(42)  # deterministic

def gen_random_field(seed_index: int) -> str:
    # Produces a field that sometimes contains commas/quotes/newlines
    t = RND.choices(["plain", "comma", "quote", "newline"], weights=[60, 20, 10, 10], k=1)[0]
    base = f"val{seed_index}"
    if t == "plain":
        return base
    if t == "comma":
        return base + ",inside"
    if t == "quote":
        return base + '"quoted"'
    if t == "newline":
        return base + "\ncontinuation"
    return base

def generate_csv(path: str, n_rows: int = 10000, n_cols: int = 5):
    # Use Python's csv.writer to create the test file
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for r in range(n_rows):
            row = [gen_random_field((r * c) % 1000) for c in range(n_cols)]
            writer.writerow(row)

def benchmark_reader(path: str, runs: int = 3):
    results = {"builtin": [], "custom": []}
    for _ in range(runs):
        t0 = time.perf_counter()
        with open(path, newline="", encoding="utf-8") as f:
            r = csv.reader(f)
            for _ in r:
                pass
        results["builtin"].append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        for _ in CustomCSVReader(path):
            pass
        results["custom"].append(time.perf_counter() - t0)

    # average
    return {k: sum(v) / len(v) for k, v in results.items()}

def benchmark_writer(rows, path_builtin: str, path_custom: str, runs: int = 3):
    results = {"builtin": [], "custom": []}
    for _ in range(runs):
        t0 = time.perf_counter()
        with open(path_builtin, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            for r in rows:
                w.writerow(r)
        results["builtin"].append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        w = CustomCSVWriter(path_custom)
        w.write_rows(rows)
        w.close()
        results["custom"].append(time.perf_counter() - t0)

    return {k: sum(v) / len(v) for k, v in results.items()}


if __name__ == "__main__":
    CSV_PATH = "big_test.csv"
    N_ROWS = 100000  # change to 100000 for final required benchmark; use smaller to test faster
    N_COLS = 5

    if not os.path.exists(CSV_PATH):
        print(f"Generating {N_ROWS} rows x {N_COLS} cols synthetic CSV (may take time)...")
        generate_csv(CSV_PATH, n_rows=N_ROWS, n_cols=N_COLS)
        print("Generated synthetic CSV:", CSV_PATH)

    print("Benchmarking reader (this will run each reader 3 times and average)...")
    rtimes = benchmark_reader(CSV_PATH, runs=3)
    print("Reader average times (seconds):", rtimes)

    # writer benchmark: prepare rows in memory (be careful with memory)
    SAMPLE_ROWS = []
    W_ROWS = 20000  # use fewer rows to benchmark writer
    print(f"Preparing {W_ROWS} sample rows for writer benchmark...")
    for i in range(W_ROWS):
        SAMPLE_ROWS.append([gen_random_field(i * j + 1) for j in range(N_COLS)])

    print("Benchmarking writer (this will run each writer 3 times and average)...")
    wtimes = benchmark_writer(SAMPLE_ROWS, "tmp_builtin.csv", "tmp_custom.csv", runs=3)
    print("Writer average times (seconds):", wtimes)
