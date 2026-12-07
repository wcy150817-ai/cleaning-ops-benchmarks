# Cleaning Operations Benchmarks & Custodial Math (2026 Open Dataset)

[![Verify Benchmarks & Formulas](https://github.com/wcy150817-ai/cleaning-ops-benchmarks/actions/workflows/ci.yml/badge.svg)](https://github.com/wcy150817-ai/cleaning-ops-benchmarks/actions/workflows/ci.yml)

Open, machine-readable CSV reference tables and zero-dependency Python 3.10+ formulas for commercial janitorial bidding, chemical dilution safety, exterior soft-wash batching, inventory par-level control, Schedule C bookkeeping ratios, and Main Street dry cleaner SDE valuation.

Interactive browser companions (no login required) are hosted at **[PureWear Space Calculators](https://tool.purewearspace.com/)**.

---

## Datasets Included (`data/`)

All 7 CSV datasets are schema-validated, primary-key unique, and provenance-tagged in CI.

| File | Rows | Scope | Interactive Companion |
| :--- | :---: | :--- | :--- |
| `data/issa_production_rates.csv` | 10 | Commercial & residential cleaning production rates (`sq ft/hr` and `min/fixture`) | [Cleaning Time Estimator](https://tool.purewearspace.com/tools/time-estimator/) |
| `data/chemical_dilution_ratios.csv` | 8 | Exact US fl oz & mL concentrate volumes (`1:4` to `1:256`) across 32 oz, 1-gal, and 5-gal containers | [Chemical Mixing Guide](https://tool.purewearspace.com/tools/mixing-guide/) |
| `data/chemical_incompatibility_matrix.csv` | 6 | High-risk janitorial chemical pairings, reaction hazards (chlorine/chloramine/peracetic acid), and safe alternatives | [Chemical Safety Checker](https://tool.purewearspace.com/tools/chemical-safety-checker/) |
| `data/cleaning_pnl_and_sde_benchmarks_2026.csv` | 15 | Residential & commercial cleaning Schedule C P&L ranges plus Main Street dry cleaner SDE/EBITDA multiples | [Dry Cleaner Valuation Calculator](https://tool.purewearspace.com/tools/dry-cleaner-valuation-calculator/) |
| `data/janitorial_par_level_and_laundry_standards.csv` | 10 | Reorder point (ROP), ceiling Par Level, healthcare laundry sanitation (CDC), microfiber care, and OSHA HazCom inventory rules | [Janitorial Inventory & Par Tracker](https://tool.purewearspace.com/tools/inventory-tracker/) |
| `data/soft_wash_sh_dilution_chart.csv` | 11 | Exact `C1*V1 = C2*V2` sodium hypochlorite (NaOCl) batch mixes (`10.0%` & `12.5%` stock) distinguishing ARMA roof guidance from contractor field ranges | [Soft Wash Bleach Dilution Calculator](https://tool.purewearspace.com/tools/soft-wash-bleach-dilution-calculator/) |
| `data/janitorial_chart_of_accounts_2026.csv` | 11 | Janitorial Chart of Accounts (`4100`–`6200`) mapped to 2026 IRS Schedule C lines, Form 4562, and Treas. Reg. §1.263(a)-1(f) | [Sanitary Expense Accounting Calculator](https://tool.purewearspace.com/tools/sanitary-expense-accounting-calculator/) |

---

## Data Dictionary & `source_basis` Taxonomy

Every row across all 7 CSV files includes a controlled `source_basis` value so downstream analysts can distinguish exact mathematical identities and federal standards from practitioner planning ranges:

| `source_basis` Value | Meaning |
| :--- | :--- |
| `arithmetic_identity` | Exact mathematical formula or unit conversion (`1:X` total-parts dilution, `C1*V1 = C2*V2`, ROP/Par/Order equations). |
| `regulatory_standard` | Statutory or official federal agency rule/guideline (OSHA 29 CFR 1910.1200, CDC Environmental Infection Control & Laundry Guidelines, IRS Schedule C Part III Line 36). |
| `regulatory_and_planning_range` | Row pairing a statutory 2026 tax threshold/rate (IRS Notice 2026-10 / Announcement 2026-11 mileage rates, `$2,500` de minimis Safe Harbor, Form 4562 Section 179) with an industry `% of revenue` planning range. |
| `arma_technical_bulletin` | Asphalt Roofing Manufacturers Association (ARMA) published roof algae cleaning bulletin (`50:50` household 5%–6% NaOCl + water ≈ `2.5%–3.0%` NaOCl, low-pressure spray, gentle rinse). |
| `chemical_safety_reference` | Peer-reviewed chemical reactivity, SDS guidance, and manufacturer textile/surfactant chemistry limits. |
| `industry_planning_range` | General commercial/residential cleaning operational or financial planning benchmark (not a legal mandate). |
| `contractor_field_range` | Exterior soft-wash practitioner strength range outside the ARMA roof bulletin (e.g., vinyl siding `1.0%–2.0%`, concrete/heavy stucco `4.0%–5.0%`). |
| `brokerage_market_range` | Published Main Street business brokerage valuation multiple and occupancy ratio ranges. |

---

## Quick Start (Python 3.10+, Standard Library Only)

All 7 functions in `python/cleaning_math.py` enforce finite numeric bounds and raise `ValueError` on invalid, negative, `NaN`, or non-positive earnings inputs.

```python
from python.cleaning_math import (
    dilution_volumes_oz,
    bleach_ppm_dilution_ml,
    commercial_bid_price,
    dry_cleaner_sde_valuation,
    janitorial_par_and_rop,
    soft_wash_batch_mix,
    consumable_resale_price,
)

# 1. Exact 1:64 total-parts dilution for a 32 fl oz spray bottle
print(dilution_volumes_oz(target_oz=32.0, ratio_x=64))
# {'concentrate_oz': 0.49, 'water_oz': 31.51, 'concentrate_ml': 14.6, 'water_ml': 931.8}

# 2. Target 1,000 ppm NaOCl solution from 5.25% household bleach in 1,000 mL
print(bleach_ppm_dilution_ml(stock_pct=5.25, target_ppm=1000, total_ml=1000))
# {'bleach_ml': 19.05, 'water_ml': 980.95}

# 3. Commercial cleaning bid with loaded labor burden and gross margin divisor
print(commercial_bid_price(labor_hours=12.0, base_wage=18.0, burden_pct=0.22, supply_pct=0.04, target_margin_pct=0.35))
# {'loaded_hourly_cost': 21.96, 'direct_labor_cost': 263.52, 'supply_cost': 17.28, 'quote_price': 432.0, 'gross_profit': 151.2, 'gross_margin_pct': 35.0}

# 4. Independent dry cleaner SDE valuation (base tiers synced 1:1 with CSV)
print(dry_cleaner_sde_valuation(revenue=450000, net_profit=62000, owner_pay=65000, da_interest=15000, add_backs=6000))
# {'sde': 148000.0, 'sde_margin_pct': 32.9, 'applied_multiple': 2.2, 'low_valuation': 288600.0, 'mid_valuation': 325600.0, 'high_valuation': 362600.0, 'implied_revenue_multiple': 0.72}

# 5. Janitorial inventory Reorder Point (ROP), Par Level, and replenishment order quantity
print(janitorial_par_and_rop(daily_usage=4.0, lead_time_days=5.0, audit_cycle_days=7.0, safety_buffer_pct=0.25, on_hand=22.0))
# {'lead_time_demand': 20.0, 'cycle_demand': 28.0, 'safety_stock': 7.0, 'reorder_point': 27.0, 'par_level': 35.0, 'top_up_to_par_qty': 13.0, 'recommended_order_qty': 13.0, 'needs_reorder': True}

# 6. Soft-wash NaOCl batch mix + optional 10:1 downstream injector wall strengths (raw stock vs. diluted batch)
print(soft_wash_batch_mix(tank_gal=50.0, target_sh_pct=3.0, stock_sh_pct=12.5, surfactant_oz_per_gal=1.0, injector_ratio=10.0))
# {'sh_gal': 12.0, 'water_gal': 38.0, 'surfactant_oz': 50.0, 'target_sh_pct': 3.0, 'stock_sh_pct': 12.5, 'downstream_raw_stock_wall_sh_pct': 1.14, 'downstream_batch_wall_sh_pct': 0.27}

# 7. Billable restroom consumable resale price (gross margin divisor vs. cost markup)
print(consumable_resale_price(wholesale_cost=42.0, target_margin_pct=0.30))
# {'wholesale_cost': 42.0, 'resale_price': 60.0, 'gross_profit': 18.0, 'gross_margin_pct': 30.0, 'markup_pct': 42.86}
```

### Run Verification Suite Locally

```bash
python3 -m unittest discover -s tests -v
```

---

## Embeddable Estimate Widget

Cleaning contractors who want a zero-dependency instant estimate widget for static websites can use the standalone embed tool at [Free Cleaning Estimate Widget](https://tool.purewearspace.com/tools/cleaning-estimate-widget/).

---

## Citation

If you reference these formulas or open CSV datasets in reports, training materials, or software, please use the metadata in [`CITATION.cff`](CITATION.cff).

## License & Regulatory Disclaimer

Licensed under the **MIT License** (see [`LICENSE`](LICENSE)).

All figures are educational operational planning references compiled from public regulatory standards and industry ranges, including OSHA HazCom (`29 CFR 1910.1200`), CDC disinfection and healthcare laundry guidelines, ARMA roof cleaning technical bulletins, and 2026 IRS guidance (`Notice 2026-10` Jan–Jun `$0.725/mi`, `Announcement 2026-11` Jul–Dec `$0.760/mi`, Schedule C, and `Treas. Reg. §1.263(a)-1(f)`). Always follow EPA-registered product labels and Safety Data Sheets (SDS) before mixing chemicals, and verify tax, accounting, or business valuation decisions with a licensed CPA or certified appraiser.
