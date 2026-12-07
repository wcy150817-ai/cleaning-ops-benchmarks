import contextlib
import csv
import io
import math
import pathlib
import re
import unittest

from python.cleaning_math import (
    bleach_ppm_dilution_ml,
    commercial_bid_price,
    consumable_resale_price,
    dilution_volumes_oz,
    dry_cleaner_sde_valuation,
    janitorial_par_and_rop,
    soft_wash_batch_mix,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

VALID_SOURCE_BASES = {
    "arithmetic_identity",
    "regulatory_standard",
    "regulatory_and_planning_range",
    "arma_technical_bulletin",
    "chemical_safety_reference",
    "industry_planning_range",
    "contractor_field_range",
    "brokerage_market_range",
}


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

    def test_dry_cleaner_sde_valuation_tiers_match_csv(self):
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

        with (DATA_DIR / "cleaning_pnl_and_sde_benchmarks_2026.csv").open("r", encoding="utf-8") as f:
            rows = {r["segment"]: float(r["typical_benchmark"]) for r in csv.DictReader(f) if r["unit"] == "x_SDE"}

        self.assertEqual(dry_cleaner_sde_valuation(250000, 80000)["applied_multiple"], rows["Dry Cleaner (<$100k SDE)"])
        self.assertEqual(dry_cleaner_sde_valuation(500000, 180000)["applied_multiple"], rows["Dry Cleaner ($100k-$250k SDE)"])
        self.assertEqual(dry_cleaner_sde_valuation(900000, 350000)["applied_multiple"], rows["Dry Cleaner ($250k-$500k SDE)"])
        self.assertEqual(dry_cleaner_sde_valuation(1600000, 600000)["applied_multiple"], rows["Dry Cleaner ($500k+ SDE)"])

    def test_janitorial_par_and_rop_standard_and_long_lead_time(self):
        # Standard case: lead_time_days < audit_cycle_days, below ROP
        low_res = janitorial_par_and_rop(daily_usage=2.0, lead_time_days=3.0, audit_cycle_days=7.0, safety_buffer_pct=0.25, on_hand=5.0)
        self.assertEqual(low_res["lead_time_demand"], 6.0)
        self.assertEqual(low_res["cycle_demand"], 14.0)
        self.assertEqual(low_res["safety_stock"], 3.5)
        self.assertEqual(low_res["reorder_point"], 9.5)
        self.assertEqual(low_res["par_level"], 17.5)
        self.assertEqual(low_res["top_up_to_par_qty"], 12.5)
        self.assertEqual(low_res["recommended_order_qty"], 12.5)
        self.assertTrue(low_res["needs_reorder"])

        # Healthy stock above ROP: periodic top-up deficit exists, but no ROP-triggered order
        ok_res = janitorial_par_and_rop(daily_usage=2.0, lead_time_days=3.0, audit_cycle_days=7.0, safety_buffer_pct=0.25, on_hand=15.0)
        self.assertFalse(ok_res["needs_reorder"])
        self.assertEqual(ok_res["top_up_to_par_qty"], 2.5)
        self.assertEqual(ok_res["recommended_order_qty"], 0.0)

        # Long freight lead time (lead_time_days > audit_cycle_days): par_level >= reorder_point invariant
        long_lt_full = janitorial_par_and_rop(daily_usage=2.0, lead_time_days=10.0, audit_cycle_days=7.0, safety_buffer_pct=0.25, on_hand=23.5)
        self.assertGreaterEqual(long_lt_full["par_level"], long_lt_full["reorder_point"])
        self.assertEqual(long_lt_full["par_level"], 23.5)
        self.assertEqual(long_lt_full["top_up_to_par_qty"], 0.0)
        self.assertEqual(long_lt_full["recommended_order_qty"], 0.0)
        self.assertFalse(long_lt_full["needs_reorder"])

        long_lt_below = janitorial_par_and_rop(daily_usage=2.0, lead_time_days=10.0, audit_cycle_days=7.0, safety_buffer_pct=0.25, on_hand=17.5)
        self.assertGreaterEqual(long_lt_below["par_level"], long_lt_below["reorder_point"])
        self.assertTrue(long_lt_below["needs_reorder"])
        self.assertEqual(long_lt_below["top_up_to_par_qty"], 6.0)
        self.assertEqual(long_lt_below["recommended_order_qty"], 6.0)

    def test_soft_wash_batch_mix_and_downstream_injector(self):
        res = soft_wash_batch_mix(tank_gal=50.0, target_sh_pct=2.5, stock_sh_pct=12.5, surfactant_oz_per_gal=1.0, injector_ratio=10.0)
        self.assertEqual(res["sh_gal"], 10.0)
        self.assertEqual(res["water_gal"], 40.0)
        self.assertEqual(res["surfactant_oz"], 50.0)
        self.assertEqual(res["downstream_raw_stock_wall_sh_pct"], 1.14)
        self.assertEqual(res["downstream_batch_wall_sh_pct"], 0.23)
        self.assertNotIn("downstream_wall_sh_pct", res)

    def test_consumable_resale_price_margin_vs_markup(self):
        by_margin = consumable_resale_price(42.0, target_margin_pct=0.30)
        self.assertEqual(by_margin["resale_price"], 60.0)
        self.assertEqual(by_margin["gross_profit"], 18.0)
        self.assertEqual(by_margin["gross_margin_pct"], 30.0)
        self.assertAlmostEqual(by_margin["markup_pct"], 42.86, places=2)

        by_markup = consumable_resale_price(42.0, markup_pct=0.30)
        self.assertEqual(by_markup["resale_price"], 54.6)
        self.assertEqual(by_markup["gross_profit"], 12.6)
        self.assertAlmostEqual(by_markup["gross_margin_pct"], 23.08, places=2)
        self.assertEqual(by_markup["markup_pct"], 30.0)

    def test_invalid_inputs_raise_value_error(self):
        for args in [(0, 64), (-10, 64), (32, 0), (32, -1), (math.nan, 64), (32, math.inf)]:
            with self.assertRaises(ValueError):
                dilution_volumes_oz(*args)
        for args in [(0, 1000, 1000), (105, 1000, 1000), (5.25, 52500, 1000), (5.25, -100, 1000), (5.25, 1000, 0)]:
            with self.assertRaises(ValueError):
                bleach_ppm_dilution_ml(*args)
        for kwargs in [
            {"labor_hours": 0, "base_wage": 20},
            {"labor_hours": 10, "base_wage": -5},
            {"labor_hours": 10, "base_wage": 20, "burden_pct": -0.1},
            {"labor_hours": 10, "base_wage": 20, "supply_pct": -0.02},
            {"labor_hours": 10, "base_wage": 20, "target_margin_pct": 0.95},
            {"labor_hours": 10, "base_wage": 20, "supply_pct": 0.40, "target_margin_pct": 0.65},
            {"labor_hours": math.nan, "base_wage": 20},
        ]:
            with self.assertRaises(ValueError):
                commercial_bid_price(**kwargs)
        for args in [(0, 50000), (-100000, 50000), (300000, -20000), (300000, 0), (math.inf, 50000)]:
            with self.assertRaises(ValueError):
                dry_cleaner_sde_valuation(*args)
        for kwargs in [
            {"daily_usage": 0, "lead_time_days": 3},
            {"daily_usage": 2, "lead_time_days": -1},
            {"daily_usage": 2, "lead_time_days": 3, "audit_cycle_days": 0},
            {"daily_usage": 2, "lead_time_days": 3, "safety_buffer_pct": -0.1},
            {"daily_usage": 2, "lead_time_days": 3, "on_hand": -1},
        ]:
            with self.assertRaises(ValueError):
                janitorial_par_and_rop(**kwargs)
        for kwargs in [
            {"tank_gal": 0, "target_sh_pct": 2.0},
            {"tank_gal": 50, "target_sh_pct": 12.5, "stock_sh_pct": 12.5},
            {"tank_gal": 50, "target_sh_pct": 15.0, "stock_sh_pct": 12.5},
            {"tank_gal": 50, "target_sh_pct": 2.0, "stock_sh_pct": 105.0},
            {"tank_gal": 50, "target_sh_pct": 2.0, "surfactant_oz_per_gal": -1.0},
            {"tank_gal": 50, "target_sh_pct": 2.0, "injector_ratio": 0},
        ]:
            with self.assertRaises(ValueError):
                soft_wash_batch_mix(**kwargs)
        for kwargs in [
            {"wholesale_cost": 0, "target_margin_pct": 0.3},
            {"wholesale_cost": 40},
            {"wholesale_cost": 40, "target_margin_pct": 0.3, "markup_pct": 0.4},
            {"wholesale_cost": 40, "target_margin_pct": 1.0},
            {"wholesale_cost": 40, "target_margin_pct": -0.1},
            {"wholesale_cost": 40, "markup_pct": -0.1},
        ]:
            with self.assertRaises(ValueError):
                consumable_resale_price(**kwargs)

    def test_csv_dilution_table_math_back_substitution(self):
        with (DATA_DIR / "chemical_dilution_ratios.csv").open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 8)
        for r in rows:
            rx = float(r["ratio_x"])
            b32 = dilution_volumes_oz(32.0, rx)
            g128 = dilution_volumes_oz(128.0, rx)
            b5g = dilution_volumes_oz(640.0, rx)
            self.assertLessEqual(abs(b32["concentrate_oz"] - float(r["bottle_32oz_concentrate_oz"])), 0.02, r["ratio_label"])
            self.assertLessEqual(abs(b32["concentrate_ml"] - float(r["bottle_32oz_concentrate_ml"])), 0.2, r["ratio_label"])
            self.assertLessEqual(abs(g128["concentrate_oz"] - float(r["gallon_128oz_concentrate_oz"])), 0.02, r["ratio_label"])
            self.assertLessEqual(abs(g128["concentrate_ml"] - float(r["gallon_128oz_concentrate_ml"])), 0.5, r["ratio_label"])
            self.assertLessEqual(abs(b5g["concentrate_oz"] - float(r["bucket_5gal_concentrate_oz"])), 0.02, r["ratio_label"])
            self.assertLessEqual(abs(b5g["concentrate_ml"] - float(r["bucket_5gal_concentrate_ml"])), 1.0, r["ratio_label"])

    def test_csv_soft_wash_table_math_back_substitution(self):
        with (DATA_DIR / "soft_wash_sh_dilution_chart.csv").open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 10)
        for r in rows:
            calc = soft_wash_batch_mix(
                tank_gal=float(r["tank_gal"]),
                target_sh_pct=float(r["target_sh_pct"]),
                stock_sh_pct=float(r["stock_sh_pct"]),
                surfactant_oz_per_gal=1.0,
            )
            self.assertLessEqual(abs(calc["sh_gal"] - float(r["sh_gal"])), 0.05, r["mix_id"])
            self.assertLessEqual(abs(calc["water_gal"] - float(r["water_gal"])), 0.05, r["mix_id"])
            self.assertLessEqual(abs(calc["surfactant_oz"] - float(r["surfactant_oz"])), 0.1, r["mix_id"])

    def test_all_7_csv_schemas_bounds_and_primary_keys(self):
        schemas = {
            "issa_production_rates.csv": (
                ["area_type", "task_description", "unit", "rate_low", "rate_typical", "rate_high", "source_basis", "notes"],
                ("area_type", "task_description"),
                ("rate_low", "rate_typical", "rate_high"),
            ),
            "chemical_dilution_ratios.csv": (
                ["ratio_label", "ratio_x", "bottle_32oz_concentrate_oz", "bottle_32oz_concentrate_ml", "gallon_128oz_concentrate_oz", "gallon_128oz_concentrate_ml", "bucket_5gal_concentrate_oz", "bucket_5gal_concentrate_ml", "source_basis", "typical_application"],
                ("ratio_label",),
                None,
            ),
            "chemical_incompatibility_matrix.csv": (
                ["chemical_a", "chemical_b", "hazard_level", "toxic_product", "primary_health_risk", "safe_alternative", "source_basis"],
                ("chemical_a", "chemical_b"),
                None,
            ),
            "cleaning_pnl_and_sde_benchmarks_2026.csv": (
                ["segment", "metric_category", "metric_name", "low_benchmark", "typical_benchmark", "high_benchmark", "unit", "source_basis", "reference_notes"],
                ("segment", "metric_name"),
                ("low_benchmark", "typical_benchmark", "high_benchmark"),
            ),
            "janitorial_par_level_and_laundry_standards.csv": (
                ["standard_id", "domain", "parameter_name", "value_or_formula", "unit", "regulatory_or_standard_ref", "source_basis", "operational_notes"],
                ("standard_id",),
                None,
            ),
            "soft_wash_sh_dilution_chart.csv": (
                ["mix_id", "stock_sh_pct", "target_sh_pct", "tank_gal", "sh_gal", "water_gal", "surfactant_oz", "surface_application", "source_basis", "application_notes"],
                ("mix_id",),
                None,
            ),
            "janitorial_chart_of_accounts_2026.csv": (
                ["account_code", "account_name", "pnl_classification", "target_pct_low", "target_pct_typical", "target_pct_high", "irs_schedule_c_mapping", "source_basis", "accounting_notes"],
                ("account_code",),
                ("target_pct_low", "target_pct_typical", "target_pct_high"),
            ),
        }

        for filename, (expected_cols, pk_cols, ordered_cols) in schemas.items():
            path = DATA_DIR / filename
            self.assertTrue(path.exists(), f"Missing dataset {filename}")
            with path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                self.assertEqual(reader.fieldnames, expected_cols, f"Header mismatch in {filename}")
                rows = list(reader)
            self.assertGreaterEqual(len(rows), 6, f"{filename} should have >= 6 rows")

            seen_pks = set()
            for idx, row in enumerate(rows, start=2):
                self.assertNotIn(None, row, f"Extra columns at {filename}:{idx}")
                for col, val in row.items():
                    self.assertIsNotNone(val, f"Missing value in {filename}:{idx}:{col}")
                    self.assertTrue(val.strip() != "", f"Blank cell in {filename}:{idx}:{col}")
                self.assertIn(row["source_basis"], VALID_SOURCE_BASES, f"Unknown source_basis in {filename}:{idx}")
                pk = tuple(row[c] for c in pk_cols)
                self.assertNotIn(pk, seen_pks, f"Duplicate PK {pk} in {filename}")
                seen_pks.add(pk)
                if ordered_cols:
                    lo, typ, hi = (float(row[c]) for c in ordered_cols)
                    self.assertLessEqual(lo, typ, f"low > typical in {filename}:{idx}")
                    self.assertLessEqual(typ, hi, f"typical > high in {filename}:{idx}")

    def test_cross_csv_coa_revenue_closure_and_line22_additive_identity(self):
        with (DATA_DIR / "cleaning_pnl_and_sde_benchmarks_2026.csv").open("r", encoding="utf-8") as f:
            pnl_rows = list(csv.DictReader(f))
        with (DATA_DIR / "janitorial_chart_of_accounts_2026.csv").open("r", encoding="utf-8") as f:
            coa_list = list(csv.DictReader(f))
        coa_rows = {r["account_code"]: r for r in coa_list}

        # Operating revenue typical shares must sum cleanly to 100.0%
        rev_typical_sum = sum(
            float(r["target_pct_typical"])
            for r in coa_list
            if r["pnl_classification"] == "Operating Revenue"
        )
        self.assertAlmostEqual(rev_typical_sum, 100.0, places=2)

        # Mutually exclusive COA accounts 5210 + 5215 must equal Broad Line 22 identically (zero double counting)
        core_pnl = next(r for r in pnl_rows if "Account 5210" in r["metric_name"])
        broad_pnl = next(r for r in pnl_rows if "Broad Job Supplies" in r["metric_name"])

        for pnl_col, coa_col in [
            ("low_benchmark", "target_pct_low"),
            ("typical_benchmark", "target_pct_typical"),
            ("high_benchmark", "target_pct_high"),
        ]:
            self.assertAlmostEqual(float(core_pnl[pnl_col]), float(coa_rows["5210"][coa_col]), places=2)
            combined = float(coa_rows["5210"][coa_col]) + float(coa_rows["5215"][coa_col])
            self.assertAlmostEqual(combined, float(broad_pnl[pnl_col]), places=2)

    def test_readme_python_examples_match_live_output(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        match = re.search(r"```python\n(.*?)\n```", readme, re.S)
        self.assertIsNotNone(match, "README.md must contain a runnable Python Quick Start block")
        code = match.group(1)
        expected_lines = [line.strip()[2:] for line in code.splitlines() if line.strip().startswith("# {")]
        self.assertEqual(len(expected_lines), 7, "README.md Quick Start must verify all 7 functions")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(code, {})
        actual_lines = buf.getvalue().strip().splitlines()
        self.assertEqual(actual_lines, expected_lines)

    def test_anti_leak_no_marketing_or_non_english_artifacts(self):
        forbidden_file = "DISTRIBUTION" + "_KIT.md"
        self.assertFalse((REPO_ROOT / forbidden_file).exists(), "Private promo artifact must not exist in public repo")

        cjk_re = re.compile(r"[\u4e00-\u9fff]")
        banned_terms = (
            "back" + "link",
            "distribution" + r"[\s_]+" + "kit",
        )
        banned_re = re.compile(r"\b(" + "|".join(banned_terms) + r")\b", re.I)

        target_files = set()
        for pattern in ("*.md", "*.csv", "*.py", "*.cff", "*.yml", "*.yaml", "*.txt", "*.json"):
            target_files.update(REPO_ROOT.rglob(pattern))
        gitignore = REPO_ROOT / ".gitignore"
        if gitignore.exists():
            target_files.add(gitignore)

        for path in sorted(target_files):
            if ".git" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(cjk_re.search(text), f"Unexpected CJK characters in {path}")
            self.assertIsNone(banned_re.search(text), f"Banned promotional term in {path}")


if __name__ == "__main__":
    unittest.main()
