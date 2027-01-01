"""Summarize synthetic example values; no clinical data or scientific claim."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8") as source:
        values = [float(row["value"]) for row in csv.DictReader(source)]
    if not values:
        parser.error("input must contain at least one data row")
    if not all(math.isfinite(value) for value in values):
        parser.error("input values must be finite numbers")
    mean = statistics.mean(values)
    if not math.isfinite(mean):
        parser.error("computed mean must be finite")
    print(json.dumps({"count": len(values), "mean": mean}, allow_nan=False))


if __name__ == "__main__":
    main()
