"""Core financial calculations for the NovaFin MLF Capstone suite.

All formulas are pure, deterministic, unit-testable, and aligned with the
NovaFin quantitative specification and financial engineering standards.
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Normal distribution helpers (stdlib fallback ensures tests run everywhere)
# ---------------------------------------------------------------------------
def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


# ---------------------------------------------------------------------------
# Currency / Unit Normalization
# ---------------------------------------------------------------------------
def to_crore(value: float, unit: str) -> float:
    """Convert INR monetary values from INR_RAW, INR_LAKH, or INR_CRORE to INR Crore."""
    unit_upper = unit.upper()
    if unit_upper == "INR_CRORE":
        return float(value)
    if unit_upper == "INR_LAKH":
        return float(value) / 100.0
    if unit_upper == "INR_RAW":
        return float(value) / 1e7
    raise ValueError(f"Unsupported monetary unit: {unit}")


def reconcile_rounded_allocation(
    values: Sequence[float],
    target_total: float = 1000.0,
    decimals: int = 2,
) -> List[float]:
    """Round allocation vector so displayed elements sum strictly to target_total."""
    if not values:
        return []
    rounded = [round(float(v), decimals) for v in values]
    residual = round(float(target_total) - sum(rounded), decimals)
    if residual != 0.0:
        max_idx = max(range(len(rounded)), key=lambda idx: rounded[idx])
        rounded[max_idx] = round(rounded[max_idx] + residual, decimals)
    return rounded


# ---------------------------------------------------------------------------
# Module 1: Corporate Finance — NPV & Expected NPV
# ---------------------------------------------------------------------------
def compute_project_npv(
    initial_investment: float,
    cash_flows: Sequence[float],
    discount_rate: float,
) -> float:
    """Compute Net Present Value: -I_0 + sum_{t=1..T} CF_t / (1 + r)^t."""
    pv = sum(cf / ((1.0 + discount_rate) ** t) for t, cf in enumerate(cash_flows, start=1))
    return float(pv - initial_investment)


def compute_going_concern_npv(
    initial_investment: float,
    cash_flows: Sequence[float],
    discount_rate: float,
    terminal_multiple: float = 3.0,
) -> float:
    """Compute DCF NPV including an explicit Year-T terminal value multiple on positive Year-T CF.

    When terminal_multiple == 0.0, reduces identically to compute_project_npv.
    """
    if not cash_flows:
        return float(-initial_investment)
    pv_explicit = sum(cf / ((1.0 + discount_rate) ** t) for t, cf in enumerate(cash_flows, start=1))
    tv = max(0.0, float(cash_flows[-1])) * float(terminal_multiple)
    pv_tv = tv / ((1.0 + discount_rate) ** len(cash_flows))
    return float(pv_explicit + pv_tv - initial_investment)


def compute_expected_npv_simple(prob_success: float, npv_success: float) -> float:
    """Simple probability-weighted formula: Expected NPV = P(Success) * NPV."""
    return float(prob_success * npv_success)


def compute_expected_npv_two_state(
    prob_success: float,
    npv_success: float,
    initial_investment: float,
    failure_recovery_rate: float = 0.0,
) -> float:
    """Master Plan two-state formula incorporating explicit failure-state loss.

    NPV_failure = -(1 - failure_recovery_rate) * initial_investment
    Expected_NPV = P(Success) * NPV_success + (1 - P(Success)) * NPV_failure
    """
    npv_failure = -(1.0 - failure_recovery_rate) * initial_investment
    return float(prob_success * npv_success + (1.0 - prob_success) * npv_failure)


# ---------------------------------------------------------------------------
# Module 2: Credit Risk — PD Banding, LGD, and ECL
# ---------------------------------------------------------------------------
def assign_pd_band(pd_value: float) -> str:
    """Assign illustrative PD risk categories per NovaFin underwriting policy."""
    if pd_value < 0.05:
        return "Low"
    if pd_value < 0.15:
        return "Medium"
    if pd_value < 0.30:
        return "High"
    return "Very High"


def compute_ecl(pd_value: float, lgd: float, ead: float) -> float:
    """Expected Credit Loss: ECL = PD * LGD * EAD."""
    return float(pd_value * lgd * ead)


def compute_collateral_adjusted_lgd(
    loan_amount: float,
    collateral_value: float,
    recovery_haircut: float = 0.65,
    lgd_floor: float = 0.15,
    lgd_cap: float = 0.85,
) -> float:
    """Illustrative collateral-adjusted LGD sensitivity metric.

    Effective recovery = recovery_haircut * (Collateral_Value / Loan_Amount),
    bounded so LGD stays within [lgd_floor, lgd_cap].
    """
    if loan_amount <= 0:
        return lgd_cap
    coverage = max(0.0, collateral_value / loan_amount)
    raw_lgd = 1.0 - recovery_haircut * coverage
    return float(min(lgd_cap, max(lgd_floor, raw_lgd)))


def compute_leveraged_lending_roe(
    loan_yield: float,
    annualized_el_rate: float,
    deposit_cost: float = 0.048,
    servicing_opex: float = 0.010,
    leverage_multiplier: float = 4.0,
) -> float:
    """Bank balance-sheet lending ROE on allocated equity capital.

    Each INR 1 of Board equity capital supports L units of earning loans funded by
    (L - 1) units of customer deposits:
        ROE = L * (loan_yield - servicing_opex - annualized_el_rate) - (L - 1) * deposit_cost
    """
    return float(
        leverage_multiplier * (loan_yield - servicing_opex - annualized_el_rate)
        - (leverage_multiplier - 1.0) * deposit_cost
    )


# ---------------------------------------------------------------------------
# Module 3: Fraud Detection — Cost-Sensitive Thresholding
# ---------------------------------------------------------------------------
def theoretical_bayes_threshold(cost_fn: float = 10000.0, cost_fp: float = 500.0) -> float:
    """Bayes optimal probability cutoff under calibrated probabilities: c_FP / (c_FN + c_FP)."""
    return float(cost_fp / (cost_fn + cost_fp))


def compute_fraud_operational_cost(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    cost_fn: float = 10000.0,
    cost_fp: float = 500.0,
) -> Dict[str, float]:
    """Compute FN, FP, TP, TN and total operational fraud cost (in INR)."""
    tp = fp = tn = fn = 0
    for yt, yp in zip(y_true, y_pred):
        if yt == 1 and yp == 1:
            tp += 1
        elif yt == 0 and yp == 1:
            fp += 1
        elif yt == 0 and yp == 0:
            tn += 1
        else:
            fn += 1
    total_cost = fn * cost_fn + fp * cost_fp
    n = max(1, tp + fp + tn + fn)
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "total_cost_inr": float(total_cost),
        "cost_per_1000_txns_inr": float(total_cost * 1000.0 / n),
        "alert_count": tp + fp,
        "alert_rate": float((tp + fp) / n),
        "recall": float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0,
        "precision": float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0,
    }


def find_cost_optimal_threshold(
    y_true: Sequence[int],
    y_prob: Sequence[float],
    cost_fn: float = 10000.0,
    cost_fp: float = 500.0,
    grid: Iterable[float] | None = None,
) -> Tuple[float, Dict[str, float], List[Dict[str, float]]]:
    """Sweep probability thresholds on validation data to minimize operational cost."""
    if grid is None:
        grid = [i / 200.0 for i in range(1, 199)]  # 0.005 to 0.990
    best_tau = 0.5
    best_res: Dict[str, float] = {}
    best_cost = float("inf")
    curve: List[Dict[str, float]] = []

    for tau in grid:
        preds = [1 if p >= tau else 0 for p in y_prob]
        res = compute_fraud_operational_cost(y_true, preds, cost_fn=cost_fn, cost_fp=cost_fp)
        res["threshold"] = float(tau)
        curve.append(res)
        if res["total_cost_inr"] < best_cost:
            best_cost = res["total_cost_inr"]
            best_tau = float(tau)
            best_res = res

    return best_tau, best_res, curve


# ---------------------------------------------------------------------------
# Module 6: Portfolio Analytics — Performance, Risk, VaR & CVaR
# ---------------------------------------------------------------------------
def annualized_return(returns: Sequence[float], periods_per_year: int = 252) -> float:
    """Geometric annualized return (CAGR) from periodic simple returns."""
    n = len(returns)
    if n == 0:
        return 0.0
    wealth = 1.0
    for r in returns:
        wealth *= (1.0 + r)
    if wealth <= 0:
        return -1.0
    return float(wealth ** (periods_per_year / n) - 1.0)


def annualized_volatility(returns: Sequence[float], periods_per_year: int = 252) -> float:
    """Sample annualized standard deviation of periodic returns."""
    n = len(returns)
    if n < 2:
        return 0.0
    mean_r = sum(returns) / n
    var = sum((r - mean_r) ** 2 for r in returns) / (n - 1)
    return float(math.sqrt(var) * math.sqrt(periods_per_year))


def sharpe_ratio(
    returns: Sequence[float],
    risk_free_annual: float = 0.065,
    periods_per_year: int = 252,
) -> float:
    """Annualized Sharpe ratio using periodic excess returns."""
    n = len(returns)
    if n < 2:
        return 0.0
    rf_period = risk_free_annual / periods_per_year
    excess = [r - rf_period for r in returns]
    mean_ex = sum(excess) / n
    var_ex = sum((x - mean_ex) ** 2 for x in excess) / (n - 1)
    std_ex = math.sqrt(var_ex)
    if std_ex == 0:
        return 0.0
    return float((mean_ex / std_ex) * math.sqrt(periods_per_year))


def sortino_ratio(
    returns: Sequence[float],
    risk_free_annual: float = 0.065,
    periods_per_year: int = 252,
) -> float:
    """Annualized Sortino ratio penalizing downside deviation below risk-free rate."""
    n = len(returns)
    if n < 2:
        return 0.0
    rf_period = risk_free_annual / periods_per_year
    excess = [r - rf_period for r in returns]
    downside_sq = [min(0.0, x) ** 2 for x in excess]
    downside_dev = math.sqrt(sum(downside_sq) / n)
    if downside_dev == 0:
        return 0.0
    mean_ex = sum(excess) / n
    return float((mean_ex / downside_dev) * math.sqrt(periods_per_year))


def max_drawdown(returns: Sequence[float]) -> float:
    """Maximum peak-to-trough drawdown (returned as a negative decimal, e.g., -0.25)."""
    wealth = 1.0
    peak = 1.0
    mdd = 0.0
    for r in returns:
        wealth *= (1.0 + r)
        if wealth > peak:
            peak = wealth
        dd = (wealth - peak) / peak
        if dd < mdd:
            mdd = dd
    return float(mdd)


def historical_var_cvar(
    returns: Sequence[float],
    confidence: float = 0.95,
) -> Tuple[float, float]:
    """Historical VaR and CVaR (Expected Shortfall) reported as positive loss magnitudes."""
    if not returns:
        return 0.0, 0.0
    sorted_r = sorted(returns)
    alpha = 1.0 - confidence
    idx = max(0, min(len(sorted_r) - 1, int(math.floor(alpha * len(sorted_r)))))
    var_return = sorted_r[idx]
    tail = [r for r in sorted_r if r <= var_return]
    cvar_return = sum(tail) / len(tail) if tail else var_return
    return float(-var_return), float(-cvar_return)


def portfolio_turnover(old_weights: Sequence[float], new_weights: Sequence[float]) -> float:
    """One-way portfolio turnover: 0.5 * sum |w_new - w_old|."""
    return float(0.5 * sum(abs(nw - ow) for ow, nw in zip(old_weights, new_weights)))


# ---------------------------------------------------------------------------
# Module 8: Derivatives — Black-Scholes Pricing & Greeks (European, q=0)
# ---------------------------------------------------------------------------
def black_scholes_price(
    spot: float,
    strike: float,
    time_to_maturity: float,
    rate: float,
    volatility: float,
    option_type: str,
    dividend_yield: float = 0.0,
) -> float:
    """Closed-form European Black-Scholes-Merton option price (continuous compounding)."""
    opt = option_type.strip().lower()
    if opt not in {"call", "put"}:
        raise ValueError(f"option_type must be 'Call' or 'Put', got {option_type!r}")

    if time_to_maturity <= 0 or volatility <= 0:
        intrinsic = max(0.0, spot - strike) if opt == "call" else max(0.0, strike - spot)
        return float(intrinsic)

    sqrt_t = math.sqrt(time_to_maturity)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_maturity
    ) / (volatility * sqrt_t)
    d2 = d1 - volatility * sqrt_t

    disc_q = math.exp(-dividend_yield * time_to_maturity)
    disc_r = math.exp(-rate * time_to_maturity)

    if opt == "call":
        price = spot * disc_q * _norm_cdf(d1) - strike * disc_r * _norm_cdf(d2)
    else:
        price = strike * disc_r * _norm_cdf(-d2) - spot * disc_q * _norm_cdf(-d1)
    return float(max(0.0, price))


def black_scholes_greeks(
    spot: float,
    strike: float,
    time_to_maturity: float,
    rate: float,
    volatility: float,
    option_type: str,
    dividend_yield: float = 0.0,
) -> Dict[str, float]:
    """Analytical European Black-Scholes Greeks with explicit standard units.

    Units:
      - delta: dPrice / dSpot (dimensionless)
      - gamma: d^2Price / dSpot^2
      - vega_per_1pct: price change per +1 percentage point (+0.01) move in volatility
      - theta_per_day: price change per 1 calendar day (-dPrice/dT / 365)
      - rho_per_1pct: price change per +1 percentage point (+0.01) move in interest rate
    """
    opt = option_type.strip().lower()
    if opt not in {"call", "put"}:
        raise ValueError(f"option_type must be 'Call' or 'Put', got {option_type!r}")
    if time_to_maturity <= 0 or volatility <= 0:
        return {"delta": 0.0, "gamma": 0.0, "vega_per_1pct": 0.0, "theta_per_day": 0.0, "rho_per_1pct": 0.0}

    sqrt_t = math.sqrt(time_to_maturity)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_maturity
    ) / (volatility * sqrt_t)
    d2 = d1 - volatility * sqrt_t

    disc_q = math.exp(-dividend_yield * time_to_maturity)
    disc_r = math.exp(-rate * time_to_maturity)
    pdf_d1 = _norm_pdf(d1)

    gamma = (disc_q * pdf_d1) / (spot * volatility * sqrt_t)
    vega_raw = spot * disc_q * pdf_d1 * sqrt_t  # per +1.00 (100pp) vol

    if opt == "call":
        delta = disc_q * _norm_cdf(d1)
        theta_annual = (
            -(spot * disc_q * pdf_d1 * volatility) / (2.0 * sqrt_t)
            - rate * strike * disc_r * _norm_cdf(d2)
            + dividend_yield * spot * disc_q * _norm_cdf(d1)
        )
        rho_raw = strike * time_to_maturity * disc_r * _norm_cdf(d2)
    else:
        delta = disc_q * (_norm_cdf(d1) - 1.0)
        theta_annual = (
            -(spot * disc_q * pdf_d1 * volatility) / (2.0 * sqrt_t)
            + rate * strike * disc_r * _norm_cdf(-d2)
            - dividend_yield * spot * disc_q * _norm_cdf(-d1)
        )
        rho_raw = -strike * time_to_maturity * disc_r * _norm_cdf(-d2)

    return {
        "delta": float(delta),
        "gamma": float(gamma),
        "vega_per_1pct": float(vega_raw * 0.01),
        "theta_per_day": float(theta_annual / 365.0),
        "rho_per_1pct": float(rho_raw * 0.01),
    }


def finite_difference_greeks(
    spot: float,
    strike: float,
    time_to_maturity: float,
    rate: float,
    volatility: float,
    option_type: str,
    dividend_yield: float = 0.0,
) -> Dict[str, float]:
    """Central finite-difference numerical verification of Black-Scholes Greeks."""
    ds = max(1e-3, spot * 1e-4)
    dv = 1e-4
    dr = 1e-4
    dt = min(1.0 / 3650.0, time_to_maturity * 0.1)

    p0 = black_scholes_price(spot, strike, time_to_maturity, rate, volatility, option_type, dividend_yield)
    p_s_up = black_scholes_price(spot + ds, strike, time_to_maturity, rate, volatility, option_type, dividend_yield)
    p_s_dn = black_scholes_price(spot - ds, strike, time_to_maturity, rate, volatility, option_type, dividend_yield)

    p_v_up = black_scholes_price(spot, strike, time_to_maturity, rate, volatility + dv, option_type, dividend_yield)
    p_v_dn = black_scholes_price(spot, strike, time_to_maturity, rate, volatility - dv, option_type, dividend_yield)

    p_r_up = black_scholes_price(spot, strike, time_to_maturity, rate + dr, volatility, option_type, dividend_yield)
    p_r_dn = black_scholes_price(spot, strike, time_to_maturity, rate - dr, volatility, option_type, dividend_yield)

    p_t_dn = black_scholes_price(spot, strike, time_to_maturity - dt, rate, volatility, option_type, dividend_yield)
    p_t_up = black_scholes_price(spot, strike, time_to_maturity + dt, rate, volatility, option_type, dividend_yield)

    return {
        "delta": float((p_s_up - p_s_dn) / (2.0 * ds)),
        "gamma": float((p_s_up - 2.0 * p0 + p_s_dn) / (ds * ds)),
        "vega_per_1pct": float(((p_v_up - p_v_dn) / (2.0 * dv)) * 0.01),
        "theta_per_day": float(((p_t_dn - p_t_up) / (2.0 * dt)) / 365.0),
        "rho_per_1pct": float(((p_r_up - p_r_dn) / (2.0 * dr)) * 0.01),
    }
