import subprocess
import sys
import tempfile
import unittest
from itertools import combinations, product
from pathlib import Path

from consistency import Bounds, feasible_results, read_bounds

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "synthetic_bounds.csv"


def exhaustive(results, years, months, comparisons):
    """Enumerate complete calendars directly for a small independent test."""
    possible = set()
    for calendar in product(*(row.possibilities() for row in results)):
        assigned = {(row.year, row.month): pair for row, pair in zip(results, calendar)}
        count = 0
        for month in months:
            for left, right in comparisons:
                e0, p0 = assigned[left, month]
                e1, p1 = assigned[right, month]
                count += (e0 > e1 and p0 < p1) or (e0 < e1 and p0 > p1)
        totals = {year: [sum(assigned[year, month][i] for month in months) for i in (0, 1)]
                  for year in years}
        first_e, first_p = totals[years[0]]
        last_e, last_p = totals[years[-1]]
        possible.add((count, (last_e - first_e) - (last_p - first_p)))
    return possible


class JointFeasibilityTests(unittest.TestCase):
    def test_synthetic_example(self):
        self.assertEqual(feasible_results(read_bounds(EXAMPLE)), {(0, 1), (1, 2)})

    def test_successive_year_pairs_use_same_seasonal_difference(self):
        self.assertEqual(
            feasible_results(read_bounds(EXAMPLE), successive=True),
            {(0, 1), (0, 2)},
        )

    def test_monthly_composition_matches_full_calendar_enumeration(self):
        years = [1, 2, 3]
        months = [1, 2]
        rows = [
            Bounds(1, 1, 31, 0, 1, 0, 1),
            Bounds(2, 1, 31, 0, 0, 1, 1),
            Bounds(3, 1, 31, 1, 2, 0, 1),
            Bounds(1, 2, 28, 0, 0, 0, 1),
            Bounds(2, 2, 28, 0, 1, 1, 1),
            Bounds(3, 2, 28, 0, 0, 0, 0),
        ]
        self.assertEqual(
            feasible_results(rows),
            exhaustive(rows, years, months, list(combinations(years, 2))),
        )
        self.assertEqual(
            feasible_results(rows, successive=True),
            exhaustive(rows, years, months, [(1, 2), (2, 3)]),
        )

    def test_zero_change_is_not_a_reversal(self):
        rows = [Bounds(1, 1, 31, 2, 2, 0, 0), Bounds(2, 1, 31, 2, 2, 2, 2)]
        self.assertEqual(feasible_results(rows), {(0, -2)})

    def test_rejects_invalid_bounds(self):
        with self.assertRaisesRegex(ValueError, "evening bounds"):
            Bounds(1, 1, 31, 2, 1, 0, 0)
        with self.assertRaisesRegex(ValueError, "overnight bounds"):
            Bounds(1, 1, 31, 0, 0, 0, 32)

    def test_rejects_duplicate_or_incomplete_calendar(self):
        a, b, *tail = read_bounds(EXAMPLE)
        with self.assertRaisesRegex(ValueError, "duplicate row"):
            feasible_results([a, a, b])
        with self.assertRaisesRegex(ValueError, "same two or more years"):
            feasible_results([a, b, *tail[:-1]])
        with self.assertRaisesRegex(ValueError, "no rows"):
            feasible_results([])

    def test_cli_reports_bad_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.csv"
            path.write_text("year,month\n1,1\n", encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("expected these headings", result.stderr)

    def test_cli_output(self):
        result = self.run_cli(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["F,G", "0,1", "1,2"])
        self.assertIn("2 of 4 distinct pairs", result.stderr)

    @staticmethod
    def run_cli(path):
        return subprocess.run(
            [sys.executable, str(ROOT / "consistency.py"), str(path)],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )


if __name__ == "__main__":
    unittest.main()
