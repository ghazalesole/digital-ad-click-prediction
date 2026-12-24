"""Public checks. No training file or external package is required."""
import unittest
from pathlib import Path

from analysis.click_metrics import compute, load

ROOT = Path(__file__).resolve().parents[1]


class ClickMetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(ROOT / "results/deciles.csv")

    def test_full_sample(self):
        total = self.rows[-1]
        self.assertEqual((total.impressions, total.clicks), (12000, 162))
        self.assertEqual((total.share, total.capture, total.lift), (1, 1, 1))
        self.assertAlmostEqual(total.ctr, 0.0135)

    def test_first_decile(self):
        first = self.rows[0]
        self.assertEqual((first.impressions, first.clicks), (1200, 84))
        self.assertAlmostEqual(first.ctr, 0.07)
        self.assertAlmostEqual(first.capture, 84 / 162)
        self.assertAlmostEqual(first.lift, 0.07 / 0.0135)

    def test_expanding_the_audience(self):
        first, third = self.rows[0], self.rows[2]
        self.assertEqual(third.impressions - first.impressions, 2400)
        self.assertEqual(third.clicks - first.clicks, 39)
        self.assertAlmostEqual(third.capture, 123 / 162)

    def test_uniform_scores_by_band(self):
        rows = compute([(rank, 100, 3) for rank in range(1, 11)])
        for row in rows:
            self.assertAlmostEqual(row.lift, 1)

    def test_bad_input(self):
        bands = [(rank, 100, 2) for rank in range(1, 11)]
        for bad in [bands[::-1], bands[:-1], [(1, 100, 101)] + bands[1:],
                    [(1, 99, 2)] + bands[1:], [(i, 10, 0) for i in range(1, 11)]]:
            with self.subTest(first=bad[0]), self.assertRaises(ValueError):
                compute(bad)


if __name__ == "__main__":
    unittest.main()
