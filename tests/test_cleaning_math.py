import csv
import pathlib
import unittest

from python.cleaning_math import (
    bleach_ppm_dilution_ml,
    commercial_bid_price,
    dilution_volumes_oz,
    dry_cleaner_sde_valuation,
)

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"


class TestCleaningMath(unittest.TestCase):
    def test_dilution_1_to_64_spray_bottle(self):
        res = dilution_volumes_oz(32.0, 64)
        self.assertAlmostEqual(res["concentrate_oz"], 0.49, places=2)
        self.assertAlmostEqual(res["water_oz"], 31.51, places=2)
        self.assertAlmostEqual(res["concentrate_ml"], 14.6, places=1)

    def test_bleach_1000ppm_from_525_pct(self):
        res = bleach_ppm_dilution_ml(5.25, 1000, 1000)
        self.assertAlmostEqual(res["bleach_ml"], 19.05, places=2)
        self.assertAlmostEqual(res["water_ml"], 980.95, places=2)

    def test_commercial_bid_margin_divisor(self):
        res = commercial_bid_price(10.0, 20.0, burden_pct=0.20, supply_pct=0.05, target_margin_pct=0.35)
        self.assertEqual(res["direct_labor_cost"], 240.0)
        self.assertEqual(res["quote_price"], 400.0)
        self.assertEqual(res["gross_margin_pct"], 35.0)

    def test_dry_cleaner_sde_valuation(self):
        res = dry_cleaner_sde_valuation(
            revenue=450000,
            net_profit=62000,
            owner_pay=65000,
            da_interest=15000,
            add_backs=6000,
            route_adj=-0.05,
        )
        self.assertEqual(res["sde"], 148000.0)
        self.assertEqual(res["applied_multiple"], 2.15)
        self.assertEqual(res["mid_valuation"], 318200.0)

    def test_csv_datasets_well_formed(self):
        expected = [
            "issa_production_rates.csv",
            "chemical_dilution_ratios.csv",
            "chemical_incompatibility_matrix.csv",
            "cleaning_pnl_and_sde_benchmarks_2026.csv",
        ]
        for filename in expected:
            path = DATA_DIR / filename
            self.assertTrue(path.exists(), f"Missing dataset {filename}")
            with path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertGreaterEqual(len(rows), 6, f"{filename} should have >=6 data rows")


if __name__ == "__main__":
    unittest.main()
