#!/usr/bin/env python3
"""
Automated test suite for BharatTax Local Tax Engine.
Covers Old & New Regimes (AY 2026-27 & AY 2025-26), 87A rebate + marginal relief,
surcharge + marginal relief, 234B/234C with quarterly CG deferral, PGBP/CFL,
Form 67 DTAA FTC, Schedule FA validation, and ITD JSON generation.
All test data is 100% synthetic/anonymized.
"""

import unittest
from tax_engine import evaluate_all, compute_regime, compute_slab_tax_new, compute_slab_tax_old


class TestBharatTaxEngine(unittest.TestCase):
    def test_ay2026_27_new_regime_zero_tax_up_to_12_75_lakh_salaried(self):
        # Budget 2025: Rs 12.75L gross salary - Rs 75k std ded = Rs 12.00L taxable -> Rs 0 tax via 87A
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 1_275_000},
        }
        res = evaluate_all(data)
        self.assertEqual(res["recommended_regime"], "new")
        self.assertEqual(res["new_regime"]["tax"]["gross_tax"], 0)
        self.assertEqual(res["itr_form"]["form"], "ITR-1 (Sahaj)")

    def test_ay2026_27_new_regime_87a_marginal_relief(self):
        # Taxable normal income = 12,10,000 -> slab tax is 61,500, but excess over 12L is only 10,000!
        # Marginal relief caps basic tax at Rs 10,000 (+ 4% cess = 10,400)
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 1_285_000},  # - 75k = 12,10,000
        }
        new_r = compute_regime(data, "new")
        self.assertEqual(new_r["tax"]["basic_tax"], 10_000)
        self.assertEqual(new_r["tax"]["cess"], 400)
        self.assertEqual(new_r["tax"]["gross_tax"], 10_400)

    def test_ay2026_27_new_regime_salaried_25_lakh(self):
        # 25,75,000 gross -> 25,00,000 taxable
        # Slabs: 0-4L:0, 4-8L:20k, 8-12L:40k, 12-16L:60k, 16-20L:80k, 20-24L:100k, 24-25L:30k = 3,30,000
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 2_575_000},
        }
        new_r = compute_regime(data, "new")
        self.assertEqual(new_r["tax"]["normal_slab_tax"], 330_000)
        self.assertEqual(new_r["tax"]["cess"], 13_200)
        self.assertEqual(new_r["tax"]["gross_tax"], 343_200)

    def test_old_regime_beats_new_with_heavy_deductions(self):
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 1_800_000, "hra_exempt": 360_000, "professional_tax": 2_500},
            "house_property": {"type": "self_occupied", "interest_paid": 200_000},
            "deductions": {"sec_80c": 150_000, "sec_80ccd1b_nps": 50_000, "sec_80d_health": 50_000},
        }
        res = evaluate_all(data)
        self.assertEqual(res["recommended_regime"], "old")
        self.assertGreater(res["regime_savings_inr"], 0)

    def test_itr3_pgbp_speculative_loss_isolated_and_non_spec_setoff(self):
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 3_000_000},
            "pgbp": {
                "stock_in_trade_pnl": 100_000,
                "fno_pnl": -50_000,
                "trading_expenses": 120_000,  # Net non-spec = -70,000
                "speculative_intraday_pnl": -250_000,
                "bf_speculative_loss": 80_000,
                "turnover": 15_000_000,
            },
            "other_sources": {"fd_and_foreign_interest": 100_000},
        }
        res = evaluate_all(data)
        self.assertEqual(res["itr_form"]["form"], "ITR-3")
        old_r = res["old_regime"]
        # Non-spec loss 70,000 sets off against OS 100,000 -> OS left 30,000; salary untouched by PGBP loss
        self.assertEqual(old_r["cyla_setoff"], 70_000)
        # Speculative loss isolated: 250k + 80k = 330k carried forward
        self.assertEqual(old_r["cfl"]["speculative_loss_total_cf"], 330_000)

    def test_cross_border_form67_dtaa_and_surcharge_and_234b_234c(self):
        # Synthetic ROR taxpayer with >50L income (10% surcharge), LTCG 112A exempt (<1.25L),
        # Form 67 FTC, and quarterly CG breakup
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 6_050_000},
            "house_property": {"type": "self_occupied", "interest_paid": 200_000},
            "capital_gains": {
                "stcg_normal": 40_000,
                "ltcg_112a": 100_000,  # exempt under 1.25L
                "ltcg_112": 1_000,     # 12.5% = 125
                "quarterly_stcg_normal": [0, 0, 20_000, 20_000, 0],
            },
            "other_sources": {"savings_interest": 15_000, "fd_and_foreign_interest": 85_000},
            "deductions": {"sec_80c": 150_000, "sec_80tta_ttb": 10_000},
            "form67_entries": [
                {"country": "Spain", "head": "Salary", "dtaa_article": "25", "foreign_income_inr": 2_000_000, "foreign_tax_paid_inr": 500_000},
            ],
            "taxes_paid": {
                "tds": 10_000,
                "self_assessment_tax": 1_500_000,
                "months_delay_234b": 4,
            },
            "foreign_assets": [
                {"table": "A1", "name": "Demo EU Bank", "zip_code": "28001", "peak_balance_inr": 500_000, "closing_balance_inr": 200_000}
            ],
            "bank_accounts": [
                {"bank_name": "Demo Bank", "ifsc": "HDFC0000123", "account_no": "000012345678"}
            ],
        }
        res = evaluate_all(data)
        self.assertEqual(res["itr_form"]["form"], "ITR-2")
        old_r = res["old_regime"]
        self.assertGreater(old_r["tax"]["surcharge"], 0)
        self.assertEqual(old_r["tax"]["ftc_sec90"], 500_000)
        self.assertGreater(old_r["tax"]["interest_234b"], 0)
        self.assertGreater(old_r["tax"]["interest_234c"], 0)
        # Verify ITD JSON structure
        self.assertIn("ITR2", res["itd_json"]["ITR"])
        # Audit should pass Schedule FA & IFSC
        audit_map = {c["id"]: c["status"] for c in res["audit"]}
        self.assertEqual(audit_map["schedule_fa"], "PASS")
        self.assertEqual(audit_map["bank_ifsc"], "PASS")
        self.assertEqual(audit_map["quarterly_cg"], "PASS")

    def test_audit_catches_placeholder_fa_and_bad_ifsc_and_44ab(self):
        data = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "salary": {"gross_salary": 2_000_000},
            "pgbp": {"fno_pnl": 50_000, "turnover": 120_000_000},  # >10 Cr
            "foreign_assets": [
                {"table": "A3", "name": "Demo Corp", "zip_code": "11111", "peak_balance_inr": 50_000, "closing_balance_inr": 90_000}
            ],
            "bank_accounts": [{"bank_name": "Bad IFSC Bank", "ifsc": "INVALID123"}],
        }
        res = evaluate_all(data)
        audit_map = {c["id"]: c["status"] for c in res["audit"]}
        self.assertEqual(audit_map["sec_44ab"], "FAIL")
        self.assertEqual(audit_map["schedule_fa"], "FAIL")
        self.assertEqual(audit_map["bank_ifsc"], "FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
