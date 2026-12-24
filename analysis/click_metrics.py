"""Report how many observed clicks occur in each top share of ranked impressions.

Run from the project root with Python 3.10+ and no third-party dependencies.
"""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Cutoff:
    share: float
    impressions: int
    clicks: int
    capture: float
    ctr: float
    lift: float


def compute(bands):
    """Input is ordered (decile, impression count, click count), best scores first."""
    rows = list(bands)
    if [r[0] for r in rows] != list(range(1, 11)):
        raise ValueError("Expected exactly ten bands in rank order.")
    if len({r[1] for r in rows}) != 1 or rows[0][1] <= 0:
        raise ValueError("Bands must have the same positive number of impressions.")
    if any(not 0 <= clicks <= size for _, size, clicks in rows):
        raise ValueError("Clicks must be between zero and the band size.")
    total = sum(size for _, size, _ in rows)
    positives = sum(clicks for _, _, clicks in rows)
    if positives == 0:
        raise ValueError("Capture and lift require at least one click.")
    selected = hits = 0
    result = []
    for _, size, clicks in rows:
        selected += size
        hits += clicks
        share, capture = selected / total, hits / positives
        result.append(Cutoff(share, selected, hits, capture, hits / selected, capture / share))
    return result


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        return compute((int(row["decile"]), int(row["impressions"]), int(row["clicks"]))
                       for row in reader)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="results/deciles.csv")
    args = parser.parse_args()
    print("Ranked share   Impressions   Clicks   Capture      CTR   Lift vs. average")
    for r in load(args.file):
        print(f"{r.share:>12.0%} {r.impressions:>13,} {r.clicks:>8,} {r.capture:>9.1%} "
              f"{r.ctr:>8.2%} {r.lift:>10.2f}x")


if __name__ == "__main__":
    main()
