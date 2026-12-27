"""Compare the speed of Python parsing libraries on the same work.

    pip install -r requirements.txt
    python compare.py

Every library does the same work: text in, Python value out. JSON must equal what `json.loads`
returns, and arithmetic must equal the value computed without a library. Each result is checked
before anything is timed. Libraries that are not installed, or that fail, are reported and skipped.
"""

import argparse
import json
import platform
import statistics
import time
from importlib.metadata import version

from parsers import LIBRARIES
from workloads import build


def measure(function, seconds):
    """Return the median time of a call, in milliseconds. The garbage collector stays on."""
    function()
    start = time.perf_counter()
    function()
    calls = max(1, int(0.01 / max(time.perf_counter() - start, 1e-9)))
    samples = []
    end = time.perf_counter() + seconds
    while len(samples) < 5 or time.perf_counter() < end:
        start = time.perf_counter()
        for _ in range(calls):
            function()
        samples.append((time.perf_counter() - start) / calls)
    return 1000 * statistics.median(samples)


def print_table(header, rows):
    """Print an aligned Markdown table. The first two columns are text, the others numbers."""
    widths = [max(map(len, column)) for column in zip(header, *rows)]
    rule = ["-" * width if i < 2 else "-" * (width - 1) + ":" for i, width in enumerate(widths)]
    for row in (header, rule, *rows):
        cells = (cell.ljust(width) if i < 2 else cell.rjust(width)
                 for i, (cell, width) in enumerate(zip(row, widths)))
        print("|", " | ".join(cells), "|")


def main():
    arguments = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    arguments.add_argument("--seconds", type=float, default=0.3, help="time spent on each number")
    arguments.add_argument("--rounds", type=int, default=3, help="keep the lowest of this many runs")
    arguments.add_argument("--json", help="also write the numbers to this file")
    options = arguments.parse_args()

    workloads = build()

    parsers, factories, failures = {}, {}, []
    for label, _, make_json, make_arithmetic in LIBRARIES:
        for workload, make in (("JSON", make_json), ("Arithmetic", make_arithmetic)):
            if make is None:
                continue
            try:
                parse = make()
                for text, expected in workloads[workload]:
                    if parse(text) != expected:
                        raise ValueError("wrong result")
            except Exception as error:
                failures.append(f"{label}, {workload}: {type(error).__name__}: {str(error)[:300]}")
                continue
            parsers[label, workload] = parse
            factories[label, workload] = make

    results = {}
    for round_number in range(options.rounds):
        for (label, workload), parse in parsers.items():
            times = [
                measure(lambda text=text: parse(text), options.seconds)
                for text, _ in workloads[workload]
            ]
            # ANTLR writes its parser ahead of time, so there is nothing to time here.
            create = 0.0 if label == "ANTLR4" else measure(
                factories[label, workload], options.seconds / 3
            )
            times.append(create)
            old = results.get((label, workload), times)
            results[label, workload] = [min(a, b) for a, b in zip(old, times)]
        print(f"round {round_number + 1} of {options.rounds} done", flush=True)

    versions = {label: version(dist) if dist else "stdlib" for label, dist, _, _ in LIBRARIES
                if any(key[0] == label for key in results)}
    print(f"\n{platform.python_implementation()} {platform.python_version()}, "
          f"{platform.system()} {platform.machine()}")
    for workload, texts in workloads.items():
        small, large = (len(text) for text, _ in texts)
        print(f"\n### {workload}\n")
        header = ("Library", "Version", f"{small:,} chars (ms)", f"{large:,} chars (ms)",
                  "Swiftlet LALR is, on the large text", "Create parser (ms)")
        table = []
        base = results["Swiftlet LALR", workload][1]
        rows = sorted((v[1], label, v) for (label, w), v in results.items() if w == workload)
        for _, label, (a, b, create) in rows:
            factor = f"{b / base:.1f}x faster" if b >= base else f"{base / b:.1f}x slower"
            if label == "Swiftlet LALR":
                factor = "-"
            made = "-" if label.startswith(("json.loads", "ANTLR4")) else f"{create:.3f}"
            table.append((label, versions[label], f"{a:.4f}", f"{b:.3f}", factor, made))
        print_table(header, table)

    print("\nFailures:", *failures, sep="\n  ") if failures else print("\nNo failures.")
    if options.json:
        with open(options.json, "w") as file:
            json.dump([{"library": label, "workload": w, "small_ms": v[0], "large_ms": v[1],
                        "create_ms": v[2]} for (label, w), v in results.items()], file, indent=1)


if __name__ == "__main__":
    main()
