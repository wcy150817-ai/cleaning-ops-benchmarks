# Cleaning Operations Benchmarks & Custodial Math (2026 Open Dataset)

Open, machine-readable CSV reference tables and zero-dependency Python formulas for commercial janitorial bidding, chemical dilution safety, Schedule C bookkeeping ratios, and dry cleaner SDE business valuation.

Maintained alongside the free, no-login browser calculators at **[PureWear Space Calculators](https://tool.purewearspace.com/)**.

---

## Datasets Included (`data/`)

| File | Description | Interactive Browser Tool |
| :--- | :--- | :--- |
| `data/issa_production_rates.csv` | Commercial cleaning production rates (sq ft/hr and minutes per fixture) across offices, restrooms, medical clinics, and hard floors | [Cleaning Production Rate & Time Estimator](https://tool.purewearspace.com/tools/time-estimator/) |
| `data/chemical_dilution_ratios.csv` | Exact US fl oz, mL, and kitchen spoon equivalents for `1:4` through `1:256` ratios across 32 oz spray bottles, 1-gallon jugs, and 5-gallon buckets | [Chemical Mixing Guide & OSHA Label Printer](https://tool.purewearspace.com/tools/mixing-guide/) |
| `data/chemical_incompatibility_matrix.csv` | High-risk janitorial chemical combinations, toxic reaction products (chlorine/chloramine/peracetic acid), and safe alternatives | [Chemical Safety & Incompatibility Checker](https://tool.purewearspace.com/tools/chemical-safety-checker/) |
| `data/cleaning_pnl_and_sde_benchmarks_2026.csv` | Residential & commercial cleaning P&L expense ratios (IRS Schedule C lines) plus Main Street dry cleaner SDE valuation multiples (`1.4x–4.5x`) | [Dry Cleaner Valuation Calculator](https://tool.purewearspace.com/tools/dry-cleaner-valuation-calculator/) · [Cleaning Profit & Schedule C Ledger](https://tool.purewearspace.com/tools/expense-tracker/) |

---

## Quick Start (Python 3.9+, Standard Library Only)

```python
from python.cleaning_math import (
    dilution_volumes_oz,
    bleach_ppm_dilution_ml,
    commercial_bid_price,
    dry_cleaner_sde_valuation,
)

# 1. Exact 1:64 neutral disinfectant mix for a 32 fl oz spray bottle
print(dilution_volumes_oz(target_oz=32.0, ratio_x=64))
# {'concentrate_oz': 0.49, 'water_oz': 31.51, 'concentrate_ml': 14.6, 'water_ml': 931.8}

# 2. Target 1,000 ppm NaOCl solution from 5.25% household bleach in 1,000 mL
print(bleach_ppm_dilution_ml(stock_pct=5.25, target_ppm=1000, total_ml=1000))
# {'bleach_ml': 19.05, 'water_ml': 980.95}

# 3. Commercial cleaning bid with loaded labor burden and target gross margin
print(commercial_bid_price(labor_hours=12.0, base_wage=18.0, burden_pct=0.22, supply_pct=0.04, target_margin_pct=0.35))

# 4. Independent dry cleaner SDE valuation with operational adjusters
print(dry_cleaner_sde_valuation(revenue=450000, net_profit=62000, owner_pay=65000, da_interest=15000, add_backs=6000))
```

### Run Verification Suite Locally

```bash
python3 -m unittest discover -s tests -v
```

---

## Related Open Web Tools (No Login Required)

- [Commercial & Residential Cleaning Quote Calculator](https://tool.purewearspace.com/tools/cleaning-quote-calculator/)
- [HOCl & Bleach PPM Dilution Calculator (`C1V1 = C2V2`)](https://tool.purewearspace.com/tools/hocl-bleach-dilution-calculator/)
- [Cleaning Business Payroll % of Revenue Benchmark Calculator](https://tool.purewearspace.com/tools/profit-margin-calculator/)
- [OSHA HazCom 29 CFR 1910.1200 Secondary Container Label Generator](https://tool.purewearspace.com/tools/osha-secondary-container-label-generator/)

## License & Disclaimer

MIT License (see `LICENSE`). All figures are educational planning references compiled from public standards (OSHA 29 CFR 1910.1200, IRS Schedule C, general commercial cleaning production ranges, and published brokerage multiple ranges). Always verify chemical dilution against EPA product labels/SDS and confirm financial or tax figures with licensed professionals.
