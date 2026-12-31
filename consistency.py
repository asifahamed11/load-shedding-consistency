"""Check whether two shortage summaries can follow from the same monthly counts."""

import argparse
import csv
import sys
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, pairwise, product
from pathlib import Path

COLUMNS = (
    "year",
    "month",
    "days",
    "evening_min",
    "evening_max",
    "overnight_min",
    "overnight_max",
)


@dataclass(frozen=True)
class Bounds:
    year: int
    month: int
    days: int
    evening_min: int
    evening_max: int
    overnight_min: int
    overnight_max: int

    def __post_init__(self):
        if self.year < 1 or not 1 <= self.month <= 12 or not 1 <= self.days <= 31:
            raise ValueError("year must be positive, month 1–12 and days 1–31")
        if not 0 <= self.evening_min <= self.evening_max <= self.days:
            raise ValueError("evening bounds must be ordered and lie between zero and days")
        if not 0 <= self.overnight_min <= self.overnight_max <= self.days:
            raise ValueError("overnight bounds must be ordered and lie between zero and days")

    def possibilities(self):
        """Enumerate count pairs when the two indicators have independent bounds."""
        return product(
            range(self.evening_min, self.evening_max + 1),
            range(self.overnight_min, self.overnight_max + 1),
        )


def read_bounds(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = csv.DictReader(source)
        if rows.fieldnames != list(COLUMNS):
            raise ValueError("expected these headings in order: " + ", ".join(COLUMNS))
        bounds = []
        for row in rows:
            try:
                if None in row:
                    raise ValueError("extra columns")
                bounds.append(Bounds(*(int(row[key]) for key in COLUMNS)))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {rows.line_num}: {exc}") from exc
    return bounds


def feasible_results(bounds, *, successive=False):
    """Return the exact simultaneous (reversal count, seasonal difference) values."""
    calendar = defaultdict(dict)
    for row in bounds:
        if row.year in calendar[row.month]:
            raise ValueError(f"duplicate row for year {row.year}, month {row.month}")
        calendar[row.month][row.year] = row
    if not calendar:
        raise ValueError("the input has no rows")
    years = sorted(next(iter(calendar.values())))
    if len(years) < 2 or any(sorted(rows) != years for rows in calendar.values()):
        raise ValueError("each month must contain the same two or more years")

    positions = range(len(years))
    comparisons = tuple(pairwise(positions) if successive else combinations(positions, 2))
    results = {(0, 0)}

    for month in sorted(calendar):
        contributions = set()
        for assignment in product(*(calendar[month][year].possibilities() for year in years)):
            evenings, nights = zip(*assignment)
            reversals = sum(
                (evenings[j] - evenings[i]) * (nights[j] - nights[i]) < 0
                for i, j in comparisons
            )
            difference = (evenings[-1] - evenings[0]) - (nights[-1] - nights[0])
            contributions.add((reversals, difference))

        # Distinct months use separate records. Add each possible monthly contribution.
        results = {(f + a, g + b) for f, g in results for a, b in contributions}

    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bounds", type=Path, help="CSV of monthly count bounds")
    parser.add_argument(
        "--successive",
        action="store_true",
        help="count reversals only between successive supplied years",
    )
    args = parser.parse_args()
    try:
        pairs = sorted(feasible_results(read_bounds(args.bounds), successive=args.successive))
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))

    independent_total = len({f for f, _ in pairs}) * len({g for _, g in pairs})
    print("F,G")
    for f, g in pairs:
        print(f"{f},{g}")
    print(
        f"Feasible jointly: {len(pairs)} of {independent_total} distinct pairs allowed separately.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
