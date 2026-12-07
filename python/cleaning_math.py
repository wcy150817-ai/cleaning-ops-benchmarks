"""Zero-dependency custodial math, chemical dilution, soft-wash, par-level, margin, and valuation formulas.

Interactive companion calculators: https://tool.purewearspace.com/
"""
from __future__ import annotations

import math

ML_PER_US_FL_OZ = 29.5735


def _require_finite(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def dilution_volumes_oz(target_oz: float, ratio_x: float) -> dict[str, float]:
    """Compute exact concentrate and water volumes for a 1:X total-volume dilution."""
    target_oz = _require_finite("target_oz", target_oz)
    ratio_x = _require_finite("ratio_x", ratio_x)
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
    stock_pct = _require_finite("stock_pct", stock_pct)
    target_ppm = _require_finite("target_ppm", target_ppm)
    total_ml = _require_finite("total_ml", total_ml)
    if stock_pct <= 0 or stock_pct > 100 or target_ppm <= 0 or total_ml <= 0:
        raise ValueError("stock_pct (0-100], target_ppm, and total_ml must be positive")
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
    labor_hours = _require_finite("labor_hours", labor_hours)
    base_wage = _require_finite("base_wage", base_wage)
    burden_pct = _require_finite("burden_pct", burden_pct)
    supply_pct = _require_finite("supply_pct", supply_pct)
    target_margin_pct = _require_finite("target_margin_pct", target_margin_pct)

    if labor_hours <= 0 or base_wage <= 0:
        raise ValueError("labor_hours and base_wage must be positive")
    if burden_pct < 0 or supply_pct < 0:
        raise ValueError("burden_pct and supply_pct must be non-negative")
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
    """Compute normalized SDE and risk-adjusted valuation range for a dry cleaning business.

    Tier base multiples align identically with data/cleaning_pnl_and_sde_benchmarks_2026.csv:
    <$100k SDE: 1.65x | $100k-$250k SDE: 2.20x | $250k-$500k SDE: 2.90x | $500k+ SDE: 3.50x.
    """
    revenue = _require_finite("revenue", revenue)
    net_profit = _require_finite("net_profit", net_profit)
    owner_pay = _require_finite("owner_pay", owner_pay)
    da_interest = _require_finite("da_interest", da_interest)
    add_backs = _require_finite("add_backs", add_backs)
    model_adj = _require_finite("model_adj", model_adj)
    solvent_adj = _require_finite("solvent_adj", solvent_adj)
    lease_adj = _require_finite("lease_adj", lease_adj)
    route_adj = _require_finite("route_adj", route_adj)

    if revenue <= 0:
        raise ValueError("revenue must be positive")
    sde = net_profit + owner_pay + da_interest + add_backs
    if sde <= 0:
        raise ValueError("sde must be positive for earnings-multiple valuation (evaluate negative-SDE plants on asset liquidation value)")

    if sde < 100000:
        base_mult = 1.65
    elif sde <= 250000:
        base_mult = 2.20
    elif sde <= 500000:
        base_mult = 2.90
    else:
        base_mult = 3.50

    adj_mult = max(1.00, min(4.50, base_mult + model_adj + solvent_adj + lease_adj + route_adj))
    mid_val = sde * adj_mult
    low_val = sde * max(0.85, adj_mult - 0.25)
    high_val = sde * min(4.80, adj_mult + 0.25)
    return {
        "sde": round(sde, 2),
        "sde_margin_pct": round((sde / revenue) * 100.0, 1),
        "applied_multiple": round(adj_mult, 2),
        "low_valuation": round(low_val, 2),
        "mid_valuation": round(mid_val, 2),
        "high_valuation": round(high_val, 2),
        "implied_revenue_multiple": round(mid_val / revenue, 2),
    }


def janitorial_par_and_rop(
    daily_usage: float,
    lead_time_days: float,
    audit_cycle_days: float = 7.0,
    safety_buffer_pct: float = 0.25,
    on_hand: float = 0.0,
) -> dict[str, float | bool]:
    """Compute Reorder Point (ROP), ceiling Par Level, and recommended order quantity."""
    daily_usage = _require_finite("daily_usage", daily_usage)
    lead_time_days = _require_finite("lead_time_days", lead_time_days)
    audit_cycle_days = _require_finite("audit_cycle_days", audit_cycle_days)
    safety_buffer_pct = _require_finite("safety_buffer_pct", safety_buffer_pct)
    on_hand = _require_finite("on_hand", on_hand)

    if daily_usage <= 0 or lead_time_days <= 0 or audit_cycle_days <= 0:
        raise ValueError("daily_usage, lead_time_days, and audit_cycle_days must be positive")
    if safety_buffer_pct < 0 or on_hand < 0:
        raise ValueError("safety_buffer_pct and on_hand must be non-negative")

    lead_time_demand = daily_usage * lead_time_days
    cycle_demand = daily_usage * audit_cycle_days
    safety_stock = cycle_demand * safety_buffer_pct
    reorder_point = lead_time_demand + safety_stock
    par_level = max(cycle_demand, lead_time_demand) + safety_stock
    top_up_to_par_qty = max(0.0, par_level - on_hand)
    needs_reorder = (on_hand <= reorder_point) and (top_up_to_par_qty > 0.0)
    recommended_order_qty = top_up_to_par_qty if needs_reorder else 0.0
    return {
        "lead_time_demand": round(lead_time_demand, 2),
        "cycle_demand": round(cycle_demand, 2),
        "safety_stock": round(safety_stock, 2),
        "reorder_point": round(reorder_point, 2),
        "par_level": round(par_level, 2),
        "top_up_to_par_qty": round(top_up_to_par_qty, 2),
        "recommended_order_qty": round(recommended_order_qty, 2),
        "needs_reorder": needs_reorder,
    }


def soft_wash_batch_mix(
    tank_gal: float,
    target_sh_pct: float,
    stock_sh_pct: float = 12.5,
    surfactant_oz_per_gal: float = 1.0,
    injector_ratio: float | None = None,
) -> dict[str, float]:
    """Compute exact C1*V1 = C2*V2 soft-wash NaOCl batch mix and optional downstream wall strength."""
    tank_gal = _require_finite("tank_gal", tank_gal)
    target_sh_pct = _require_finite("target_sh_pct", target_sh_pct)
    stock_sh_pct = _require_finite("stock_sh_pct", stock_sh_pct)
    surfactant_oz_per_gal = _require_finite("surfactant_oz_per_gal", surfactant_oz_per_gal)

    if tank_gal <= 0:
        raise ValueError("tank_gal must be positive")
    if not (0.0 < stock_sh_pct <= 100.0):
        raise ValueError("stock_sh_pct must be in (0, 100]")
    if not (0.0 < target_sh_pct < stock_sh_pct):
        raise ValueError("target_sh_pct must be strictly between 0 and stock_sh_pct")
    if surfactant_oz_per_gal < 0:
        raise ValueError("surfactant_oz_per_gal must be non-negative")

    sh_gal = (tank_gal * target_sh_pct) / stock_sh_pct
    water_gal = tank_gal - sh_gal
    surfactant_oz = tank_gal * surfactant_oz_per_gal
    result: dict[str, float] = {
        "sh_gal": round(sh_gal, 2),
        "water_gal": round(water_gal, 2),
        "surfactant_oz": round(surfactant_oz, 1),
        "target_sh_pct": round(target_sh_pct, 2),
        "stock_sh_pct": round(stock_sh_pct, 2),
    }

    if injector_ratio is not None:
        injector_ratio = _require_finite("injector_ratio", injector_ratio)
        if injector_ratio <= 0:
            raise ValueError("injector_ratio must be positive when provided")
        result["downstream_raw_stock_wall_sh_pct"] = round(stock_sh_pct / (injector_ratio + 1.0), 2)
        result["downstream_batch_wall_sh_pct"] = round(target_sh_pct / (injector_ratio + 1.0), 2)

    return result


def consumable_resale_price(
    wholesale_cost: float,
    *,
    target_margin_pct: float | None = None,
    markup_pct: float | None = None,
) -> dict[str, float]:
    """Compute client resale price for billable restroom consumables from either margin or markup.

    Exactly one of target_margin_pct (gross margin divisor: cost / (1 - m)) or
    markup_pct (cost multiplier: cost * (1 + k)) must be supplied.
    """
    wholesale_cost = _require_finite("wholesale_cost", wholesale_cost)
    if wholesale_cost <= 0:
        raise ValueError("wholesale_cost must be positive")

    if (target_margin_pct is None) == (markup_pct is None):
        raise ValueError("Specify exactly one of target_margin_pct or markup_pct")

    if target_margin_pct is not None:
        target_margin_pct = _require_finite("target_margin_pct", target_margin_pct)
        if not (0.0 <= target_margin_pct < 1.0):
            raise ValueError("target_margin_pct must be in [0, 1)")
        resale_price = wholesale_cost / (1.0 - target_margin_pct)
    else:
        assert markup_pct is not None
        markup_pct = _require_finite("markup_pct", markup_pct)
        if markup_pct < 0:
            raise ValueError("markup_pct must be non-negative")
        resale_price = wholesale_cost * (1.0 + markup_pct)

    gross_profit = resale_price - wholesale_cost
    achieved_margin_pct = (gross_profit / resale_price) * 100.0
    achieved_markup_pct = (gross_profit / wholesale_cost) * 100.0
    return {
        "wholesale_cost": round(wholesale_cost, 2),
        "resale_price": round(resale_price, 2),
        "gross_profit": round(gross_profit, 2),
        "gross_margin_pct": round(achieved_margin_pct, 2),
        "markup_pct": round(achieved_markup_pct, 2),
    }
