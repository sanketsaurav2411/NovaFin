"""Unit tests for core financial calculations in src/finance_utils.py."""

import math
import unittest

from src.finance_utils import (
    annualized_return,
    annualized_volatility,
    assign_pd_band,
    black_scholes_greeks,
    black_scholes_price,
    compute_collateral_adjusted_lgd,
    compute_ecl,
    compute_expected_npv_simple,
    compute_expected_npv_two_state,
    compute_fraud_operational_cost,
    compute_going_concern_npv,
    compute_leveraged_lending_roe,
    compute_project_npv,
    find_cost_optimal_threshold,
    finite_difference_greeks,
    historical_var_cvar,
    max_drawdown,
    portfolio_turnover,
    reconcile_rounded_allocation,
    sharpe_ratio,
    theoretical_bayes_threshold,
    to_crore,
)


class TestFinanceUtils(unittest.TestCase):
    def test_unit_conversions(self):
        self.assertAlmostEqual(to_crore(100.0, "INR_LAKH"), 1.0)
        self.assertAlmostEqual(to_crore(1e7, "INR_RAW"), 1.0)
        self.assertAlmostEqual(to_crore(1000.0, "INR_CRORE"), 1000.0)

    def test_reconcile_rounded_allocation(self):
        raw = [50.004, 199.836, 117.604, 30.001, 177.574, 0.0, 74.996, 349.985]
        rec = reconcile_rounded_allocation(raw, target_total=1000.0, decimals=2)
        self.assertEqual(len(rec), len(raw))
        self.assertAlmostEqual(sum(rec), 1000.0, places=6)

    def test_npv_matches_course_example(self):
        # Reference DCF validation example: I0=100, CF=[40,40,40], r=10% -> NPV = -0.5259
        npv = compute_project_npv(100.0, [40.0, 40.0, 40.0], 0.10)
        self.assertAlmostEqual(npv, -0.52592036, places=5)
        self.assertAlmostEqual(compute_going_concern_npv(100.0, [40.0, 40.0, 40.0], 0.10, terminal_multiple=0.0), npv)
        # With 3x Year-3 CF terminal value: add (3*40)/1.10^3 = 120 / 1.331 = 90.157776
        gc_npv = compute_going_concern_npv(100.0, [40.0, 40.0, 40.0], 0.10, terminal_multiple=3.0)
        self.assertAlmostEqual(gc_npv, npv + 120.0 / (1.10 ** 3), places=5)
        self.assertAlmostEqual(compute_expected_npv_simple(0.8, 50.0), 40.0)
        # Two-state: p=0.8, NPV_s=50, I0=100, rec=0.25 -> 0.8*50 + 0.2*(-75) = 25
        self.assertAlmostEqual(compute_expected_npv_two_state(0.8, 50.0, 100.0, 0.25), 25.0)

    def test_credit_risk_formulas(self):
        self.assertEqual(assign_pd_band(0.03), "Low")
        self.assertEqual(assign_pd_band(0.10), "Medium")
        self.assertEqual(assign_pd_band(0.22), "High")
        self.assertEqual(assign_pd_band(0.35), "Very High")
        self.assertAlmostEqual(compute_ecl(0.10, 0.40, 1_000_000.0), 40_000.0)
        lgd_high_collat = compute_collateral_adjusted_lgd(100.0, 200.0, recovery_haircut=0.65, lgd_floor=0.15)
        self.assertAlmostEqual(lgd_high_collat, 0.15)
        # 4x*(0.08 - 0.01 - 0.01) - 3x*0.048 = 0.24 - 0.144 = 0.096
        roe = compute_leveraged_lending_roe(0.08, 0.01, deposit_cost=0.048, servicing_opex=0.010, leverage_multiplier=4.0)
        self.assertAlmostEqual(roe, 0.096, places=6)

    def test_fraud_cost_and_bayes_threshold(self):
        tau = theoretical_bayes_threshold(10000.0, 500.0)
        self.assertAlmostEqual(tau, 500.0 / 10500.0, places=6)
        res = compute_fraud_operational_cost([1, 1, 0, 0], [1, 0, 1, 0], 10000.0, 500.0)
        self.assertEqual(res["fn"], 1)
        self.assertEqual(res["fp"], 1)
        self.assertAlmostEqual(res["total_cost_inr"], 10500.0)
        best_tau, best_res, _ = find_cost_optimal_threshold([1, 0, 0, 0], [0.8, 0.02, 0.01, 0.03])
        self.assertAlmostEqual(best_res["total_cost_inr"], 0.0)
        self.assertGreater(best_tau, 0.03)

    def test_portfolio_metrics(self):
        # Wealth path 100 -> 120 -> 110 -> 90 -> 115 -> MDD = (90-120)/120 = -0.25
        rets = [0.20, -10.0 / 120.0, -20.0 / 110.0, 25.0 / 90.0]
        self.assertAlmostEqual(max_drawdown(rets), -0.25, places=6)
        self.assertAlmostEqual(portfolio_turnover([0.5, 0.5], [0.8, 0.2]), 0.30, places=6)
        var95, cvar95 = historical_var_cvar([-0.10, -0.05, 0.01, 0.02, 0.03] * 4, confidence=0.95)
        self.assertGreaterEqual(cvar95, var95)
        self.assertGreater(annualized_volatility(rets, 252), 0.0)
        self.assertIsInstance(annualized_return(rets, 252), float)
        self.assertIsInstance(sharpe_ratio(rets, 0.065, 252), float)

    def test_black_scholes_put_call_parity_and_greeks(self):
        s, k, t, r, v = 1800.0, 1750.0, 1.0, 0.065, 0.24
        call = black_scholes_price(s, k, t, r, v, "Call", dividend_yield=0.0)
        put = black_scholes_price(s, k, t, r, v, "Put", dividend_yield=0.0)
        # Put-Call Parity: C - P = S - K * exp(-rT)
        self.assertAlmostEqual(call - put, s - k * math.exp(-r * t), places=6)

        for opt in ("Call", "Put"):
            ana = black_scholes_greeks(s, k, t, r, v, opt, dividend_yield=0.0)
            num = finite_difference_greeks(s, k, t, r, v, opt, dividend_yield=0.0)
            for greek in ana:
                self.assertAlmostEqual(ana[greek], num[greek], places=3, msg=f"{opt} {greek} mismatch")


if __name__ == "__main__":
    unittest.main()
