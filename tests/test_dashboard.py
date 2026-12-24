"""Keep the standalone dashboard synchronized with the public analysis."""
import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DashboardTests(unittest.TestCase):
    def test_embedded_counts_match_public_csv(self):
        page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        embedded = re.search(r'<script type="application/json" id="deciles">(.*?)</script>',
                             page, re.DOTALL)
        self.assertIsNotNone(embedded)
        with (ROOT / "results/deciles.csv").open(encoding="utf-8", newline="") as source:
            expected = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(source)]
        self.assertEqual(json.loads(embedded.group(1)), expected)
