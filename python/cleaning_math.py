"""Zero-dependency custodial math, chemical dilution, bidding, and dry cleaner valuation formulas.

Interactive web calculators: https://tool.purewearspace.com/
"""
from __future__ import annotations

ML_PER_US_FL_OZ = 29.5735


def dilution_volumes_oz(target_oz: float, ratio_x: float) -> dict[str, float]:
    """Compute exact concentrate and water volumes for a 1:X total-volume dilution."""
    if target_oz <= 0 or ratio_x <= 0:
        raise ValueError("target_oz and ratio_x must be positive numbers")
    concentrate_oz = target_oz / (ratio_x + 1.0)
    water_oz = target_oz - concentrate_oz
    return {
        "concentrate_oz": round(concentrate_oz, 2),
        "water_oz": round(water_oz, 2),
        "concentrate_ml": round(concentrate_oz * ML_PER_US_FL_OZ, 1),
        "water_ml": round(water_oz * ML_PER_US_FL_OZ, 1),
    }


def bleach_ppm_dilution_ml(stock_pct: float, target_ppm: float, total_ml: float) -> dict[str, float]:
    """Compute NaOCl bleach and cool water volumes using C1 * V1 = C2 * V2.

    1% sodium hypochlorite equals 10,000 ppm.
    """
    if stock_pct <= 0 or target_ppm <= 0 or total_ml <= 0:
        raise ValueError("stock_pct, target_ppm, and total_ml must be positive")
    stock_ppm = stock_pct * 10000.0
    if target_ppm >= stock_ppm:
        raise ValueError("target_ppm must be lower than stock concentration ppm")
    bleach_ml = (target_ppm * total_ml) / stock_ppm
    water_ml = total_ml - bleach_ml
    return {
        "bleach_ml": round(bleach_ml, 2),
        "water_ml": round(water_ml, 2),
    }


def commercial_bid_price(
    labor_hours: float,
    base_wage: float,
    burden_pct: float = 0.22,
    supply_pct: float = 0.04,
    target_margin_pct: float = 0.35,
) -> dict[str, float]:
    """Price a commercial cleaning job using loaded labor burden and margin divisor math."""
    if labor_hours <= 0 or base_wage <= 0:
        raise ValueError("labor_hours and base_wage must be positive")
    if not (0.0 <= target_margin_pct < 0.90):
        raise ValueError("target_margin_pct must be between 0 and 0.90")
    loaded_wage = base_wage * (1.0 + burden_pct)
    direct_labor = labor_hours * loaded_wage
    denom = 1.0 - target_margin_pct - supply_pct
    if denom <= 0:
        raise ValueError("target_margin_pct + supply_pct must be strictly below 1.0")
    quote_price = direct_labor / denom
    supply_cost = quote_price * supply_pct
    gross_profit = quote_price - direct_labor - supply_cost
    return {
        "loaded_hourly_cost": round(loaded_wage, 2),
        "direct_labor_cost": round(direct_labor, 2),
        "supply_cost": round(supply_cost, 2),
        "quote_price": round(quote_price, 2),
        "gross_profit": round(gross_profit, 2),
        "gross_margin_pct": round((gross_profit / quote_price) * 100.0, 1),
    }


def dry_cleaner_sde_valuation(
    revenue: float,
    net_profit: float,
    owner_pay: float = 0.0,
    da_interest: float = 0.0,
    add_backs: float = 0.0,
    model_adj: float = 0.0,
    solvent_adj: float = 0.0,
    lease_adj: float = 0.0,
    route_adj: float = 0.0,
) -> dict[str, float]:
    """Compute normalized SDE and risk-adjusted valuation range for a dry cleaning business."""
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    sde = net_profit + owner_pay + da_interest + add_backs
    if sde < 100000:
        base_mult = 1.65
    elif sde <= 250000:
        base_mult = 2.20
    elif sde <= 500000:
        base_mult = 2.85
    else:
        base_mult = 3.40

    adj_mult = max(1.00, min(4.50, base_mult + model_adj + solvent_adj + lease_adj + route_adj))
    mid_val = max(0.0, sde * adj_mult)
    low_val = max(0.0, sde * max(0.85, adj_mult - 0.25))
    high_val = max(0.0, sde * min(4.80, adj_mult + 0.25))
    return {
        "sde": round(sde, 2),
        "sde_margin_pct": round((sde / revenue) * 100.0, 1),
        "applied_multiple": round(adj_mult, 2),
        "low_valuation": round(low_val, 2),
        "mid_valuation": round(mid_val, 2),
        "high_valuation": round(high_val, 2),
        "implied_revenue_multiple": round(mid_val / revenue, 2),
    }
