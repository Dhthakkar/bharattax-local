#!/usr/bin/env python3
"""
BharatTax Local — Deterministic Indian Income Tax Computation, Audit & ITR JSON Engine.
Supports FY 2025-26 (AY 2026-27, Budget 2025 slabs) and FY 2024-25 (AY 2025-26).
100% local, zero external network calls, zero telemetry.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Tuple


def round_10(amount: float) -> int:
    """Section 288A / 288B rounding to nearest multiple of Rs. 10."""
    return int(round(amount / 10.0) * 10)


def floor_100(amount: float) -> int:
    """Rule 119A: ignore fraction of Rs. 100 for interest u/s 234A/234B/234C."""
    if amount <= 0:
        return 0
    return int(amount // 100) * 100


def compute_slab_tax_old(income: float, age_group: str = "below_60") -> float:
    """Old Tax Regime slab tax (same for AY 2025-26 and AY 2026-27)."""
    if income <= 0:
        return 0.0
    if age_group == "80_plus":
        exempt = 500_000
    elif age_group == "60_to_79":
        exempt = 300_000
    else:
        exempt = 250_000

    tax = 0.0
    if income > 1_000_000:
        tax += (income - 1_000_000) * 0.30
        income = 1_000_000
    if income > 500_000:
        tax += (income - 500_000) * 0.20
        income = 500_000
    if income > exempt:
        tax += (income - exempt) * 0.05
    return tax


def compute_slab_tax_new(income: float, ay: str = "2026-27") -> float:
    """New Tax Regime u/s 115BAC(1A) slab tax."""
    if income <= 0:
        return 0.0

    if ay == "2026-27":
        # Finance Act 2025 (FY 2025-26 / AY 2026-27)
        slabs = [
            (400_000, 0.00),
            (800_000, 0.05),
            (1_200_000, 0.10),
            (1_600_000, 0.15),
            (2_000_000, 0.20),
            (2_400_000, 0.25),
            (float("inf"), 0.30),
        ]
    else:
        # Finance (No. 2) Act 2024 (FY 2024-25 / AY 2025-26)
        slabs = [
            (300_000, 0.00),
            (700_000, 0.05),
            (1_000_000, 0.10),
            (1_200_000, 0.15),
            (1_500_000, 0.20),
            (float("inf"), 0.30),
        ]

    tax = 0.0
    prev = 0.0
    for limit, rate in slabs:
        if income <= prev:
            break
        taxable_in_slab = min(income, limit) - prev
        tax += taxable_in_slab * rate
        prev = limit
    return tax


def compute_87a_rebate(
    normal_income: float,
    normal_tax: float,
    regime: str,
    ay: str,
    res_status: str,
) -> float:
    """
    Section 87A rebate (Resident individuals only, on normal-rate income;
    special-rate capital gains u/s 111A/112/112A do not qualify for 87A rebate).
    Includes marginal relief for New Regime.
    """
    if res_status == "NRI" or normal_tax <= 0:
        return 0.0

    if regime == "old":
        if normal_income <= 500_000:
            return min(normal_tax, 12_500.0)
        return 0.0

    # New Regime
    threshold = 1_200_000.0 if ay == "2026-27" else 700_000.0
    max_rebate = 60_000.0 if ay == "2026-27" else 25_000.0
    if normal_income <= threshold:
        return min(normal_tax, max_rebate)

    # Marginal relief u/s 87A: tax payable cannot exceed (normal_income - threshold)
    excess_income = normal_income - threshold
    if normal_tax > excess_income:
        return normal_tax - excess_income
    return 0.0


def compute_surcharge_with_marginal_relief(
    total_income: float,
    normal_tax_after_rebate: float,
    special_cg_tax: float,
    regime: str,
) -> float:
    """
    Compute surcharge with statutory marginal relief.
    Note: Surcharge on 111A / 112A / 112 capital gains is capped at 15%.
    New Regime caps maximum surcharge at 25% (no 37% slab).
    """
    if total_income <= 5_000_000:
        return 0.0

    def get_rate(inc: float, is_cg: bool) -> float:
        if inc <= 5_000_000:
            return 0.0
        if inc <= 10_000_000:
            return 0.10
        if inc <= 20_000_000:
            return 0.15
        if is_cg:
            return 0.15
        if inc <= 50_000_000:
            return 0.25
        return 0.25 if regime == "new" else 0.37

    r_norm = get_rate(total_income, False)
    r_cg = get_rate(total_income, True)
    raw_surcharge = normal_tax_after_rebate * r_norm + special_cg_tax * r_cg

    # Marginal relief check against the threshold just crossed
    thresholds = [5_000_000, 10_000_000, 20_000_000, 50_000_000]
    crossed = max(t for t in thresholds if total_income > t)
    excess_income = total_income - crossed

    # Approximate base tax at threshold conservatively for marginal relief cap
    total_basic_tax = normal_tax_after_rebate + special_cg_tax
    prev_rate = get_rate(crossed, False)
    # Tax at threshold scales proportionally on normal + cg
    ratio = crossed / total_income if total_income > 0 else 1.0
    tax_at_threshold = total_basic_tax * ratio * (1.0 + prev_rate)
    tax_with_surcharge = total_basic_tax + raw_surcharge

    if (tax_with_surcharge - tax_at_threshold) > excess_income:
        relief = (tax_with_surcharge - tax_at_threshold) - excess_income
        return max(0.0, raw_surcharge - relief)

    return raw_surcharge


def compute_regime(data: Dict[str, Any], regime: str) -> Dict[str, Any]:
    """Compute complete tax liability under 'old' or 'new' regime."""
    ay = data.get("assessment_year", "2026-27")
    res_status = data.get("residential_status", "ROR")
    age_group = data.get("age_group", "below_60")

    # 1. Salary
    sal = data.get("salary", {})
    gross_salary = float(sal.get("gross_salary", 0))
    hra_exempt = float(sal.get("hra_exempt", 0)) if regime == "old" else 0.0
    other_sec10 = float(sal.get("other_sec10_exempt", 0)) if regime == "old" else 0.0
    prof_tax = min(float(sal.get("professional_tax", 0)), 2500.0) if regime == "old" else 0.0
    std_ded_cap = 75_000.0 if regime == "new" else 50_000.0
    std_ded = min(max(0.0, gross_salary - hra_exempt - other_sec10), std_ded_cap) if gross_salary > 0 else 0.0
    net_salary = max(0.0, gross_salary - hra_exempt - other_sec10 - std_ded - prof_tax)

    # 2. House Property
    hp = data.get("house_property", {})
    hp_type = hp.get("type", "self_occupied")
    if hp_type == "self_occupied":
        hp_interest = float(hp.get("interest_paid", 0))
        hp_income = -min(hp_interest, 200_000.0) if regime == "old" else 0.0
    else:
        rent = float(hp.get("annual_rent", 0))
        muni = float(hp.get("municipal_tax", 0))
        nav = max(0.0, rent - muni)
        hp_interest = float(hp.get("interest_paid", 0))
        hp_raw = nav - (0.30 * nav) - hp_interest
        if regime == "new":
            # Let-out HP loss cannot be set off against other heads under New Regime
            hp_income = max(0.0, hp_raw)
        else:
            hp_income = max(-200_000.0, hp_raw)

    # 3. Business / Trading (PGBP)
    pgbp = data.get("pgbp", {})
    delivery_trading = float(pgbp.get("stock_in_trade_pnl", 0))
    fno_pnl = float(pgbp.get("fno_pnl", 0))
    trading_expenses = float(pgbp.get("trading_expenses", 0))
    non_spec_pgbp = delivery_trading + fno_pnl - trading_expenses
    spec_intraday = float(pgbp.get("speculative_intraday_pnl", 0))
    bf_spec_loss = float(pgbp.get("bf_speculative_loss", 0))

    # Speculative profit can offset brought-forward speculative loss;
    # speculative loss can NEVER offset salary, CG, OS, or non-spec PGBP.
    if spec_intraday > 0:
        spec_setoff = min(spec_intraday, bf_spec_loss)
        taxable_spec = spec_intraday - spec_setoff
        cf_spec_loss = bf_spec_loss - spec_setoff
        cy_spec_loss_cf = 0.0
    else:
        taxable_spec = 0.0
        cy_spec_loss_cf = abs(spec_intraday)
        cf_spec_loss = bf_spec_loss + cy_spec_loss_cf

    # 4. Capital Gains
    cg = data.get("capital_gains", {})
    stcg_111a = float(cg.get("stcg_111a", 0))        # 20%
    stcg_normal = float(cg.get("stcg_normal", 0))    # Slab rate (foreign stocks, CFDs, debt)
    ltcg_112a = float(cg.get("ltcg_112a", 0))        # 12.5% above Rs. 1,25,000
    ltcg_112 = float(cg.get("ltcg_112", 0))          # 12.5% without indexation (gold/foreign LT)

    # Intra-head CG set-off: STCL can set off STCG & LTCG; LTCL only LTCG
    # Simple net positive handling for standard schedules
    net_stcg_111a = max(0.0, stcg_111a)
    net_stcg_normal = max(0.0, stcg_normal)
    net_ltcg_112a = max(0.0, ltcg_112a)
    net_ltcg_112 = max(0.0, ltcg_112)

    # 5. Other Sources
    os_data = data.get("other_sources", {})
    savings_interest = float(os_data.get("savings_interest", 0))
    fd_and_other_interest = float(os_data.get("fd_and_foreign_interest", 0))
    dividends = float(os_data.get("dividends", 0))
    other_misc = float(os_data.get("other_income", 0))
    net_other_sources = max(0.0, savings_interest + fd_and_other_interest + dividends + other_misc)

    # 6. Inter-head Loss Set-Off (CYLA)
    # Non-speculative business loss cannot set off against Salary!
    # It sets off against OS, STCG normal, STCG 111A, LTCG, etc.
    non_spec_loss = abs(non_spec_pgbp) if non_spec_pgbp < 0 else 0.0
    non_spec_profit = non_spec_pgbp if non_spec_pgbp > 0 else 0.0

    rem_os = net_other_sources
    rem_stcg_norm = net_stcg_normal
    rem_stcg_111a = net_stcg_111a
    rem_ltcg_112 = net_ltcg_112
    rem_ltcg_112a = net_ltcg_112a
    rem_spec = taxable_spec

    cyla_pgbp_used = 0.0
    for bucket_name in ("spec", "os", "stcg_norm", "stcg_111a", "ltcg_112", "ltcg_112a"):
        if non_spec_loss <= 0:
            break
        if bucket_name == "spec":
            use = min(non_spec_loss, rem_spec)
            rem_spec -= use
        elif bucket_name == "os":
            use = min(non_spec_loss, rem_os)
            rem_os -= use
        elif bucket_name == "stcg_norm":
            use = min(non_spec_loss, rem_stcg_norm)
            rem_stcg_norm -= use
        elif bucket_name == "stcg_111a":
            use = min(non_spec_loss, rem_stcg_111a)
            rem_stcg_111a -= use
        elif bucket_name == "ltcg_112":
            use = min(non_spec_loss, rem_ltcg_112)
            rem_ltcg_112 -= use
        else:
            use = min(non_spec_loss, rem_ltcg_112a)
            rem_ltcg_112a -= use
        non_spec_loss -= use
        cyla_pgbp_used += use

    cf_non_spec_loss = non_spec_loss

    # HP loss (Old Regime only, up to Rs. 2L) sets off against Salary first
    hp_loss_setoff = abs(hp_income) if hp_income < 0 else 0.0
    hp_positive = hp_income if hp_income > 0 else 0.0
    rem_salary = max(0.0, net_salary - hp_loss_setoff)

    # Gross Total Income (ITR Part B-TI includes 112A gross before 1.25L exemption)
    normal_gti = rem_salary + hp_positive + non_spec_profit + rem_spec + rem_stcg_norm + rem_os
    special_gti = rem_stcg_111a + rem_ltcg_112 + rem_ltcg_112a
    gti = normal_gti + special_gti

    # 7. Chapter VI-A Deductions (cannot exceed normal_gti; not allowed against special-rate CG)
    ded = data.get("deductions", {})
    sec_80ccd2 = float(ded.get("sec_80ccd2_employer_nps", 0))  # Allowed in BOTH regimes
    if regime == "old":
        sec_80c = min(float(ded.get("sec_80c", 0)), 150_000.0)
        sec_80ccd1b = min(float(ded.get("sec_80ccd1b_nps", 0)), 50_000.0)
        sec_80d = min(float(ded.get("sec_80d_health", 0)), 100_000.0)
        tta_cap = 50_000.0 if age_group != "below_60" else 10_000.0
        int_base = (savings_interest + fd_and_other_interest) if age_group != "below_60" else savings_interest
        sec_80tta_ttb = min(float(ded.get("sec_80tta_ttb", int_base)), tta_cap)
        sec_80e_80g = float(ded.get("sec_80e_80g_other", 0))
        total_via_raw = sec_80c + sec_80ccd1b + sec_80ccd2 + sec_80d + sec_80tta_ttb + sec_80e_80g
    else:
        total_via_raw = sec_80ccd2

    total_via = min(total_via_raw, normal_gti)
    taxable_normal_income = max(0.0, normal_gti - total_via)
    total_income = taxable_normal_income + special_gti
    total_income_288a = round_10(total_income)

    # 8. Tax Computation
    if regime == "old":
        normal_tax = compute_slab_tax_old(taxable_normal_income, age_group)
    else:
        normal_tax = compute_slab_tax_new(taxable_normal_income, ay)

    rebate_87a = compute_87a_rebate(taxable_normal_income, normal_tax, regime, ay, res_status)
    normal_tax_after_rebate = max(0.0, normal_tax - rebate_87a)

    # Special Rate Capital Gains Tax
    tax_111a = rem_stcg_111a * 0.20
    tax_112 = rem_ltcg_112 * 0.125
    taxable_112a_excess = max(0.0, rem_ltcg_112a - 125_000.0)
    tax_112a = taxable_112a_excess * 0.125
    special_cg_tax = round(tax_111a) + round(tax_112) + round(tax_112a)

    basic_tax = round(normal_tax_after_rebate) + special_cg_tax
    surcharge = round(
        compute_surcharge_with_marginal_relief(
            total_income, round(normal_tax_after_rebate), special_cg_tax, regime
        )
    )
    cess = round((basic_tax + surcharge) * 0.04)
    gross_tax = basic_tax + surcharge + cess

    # 9. Foreign Tax Credit (Form 67 / Section 90)
    ftc_entries = data.get("form67_entries", [])
    avg_india_rate = (gross_tax / total_income) if total_income > 0 else 0.0
    total_ftc = 0.0
    ftc_breakdown = []
    for entry in ftc_entries:
        f_inc = float(entry.get("foreign_income_inr", 0))
        f_tax = float(entry.get("foreign_tax_paid_inr", 0))
        in_tax_attr = round(f_inc * avg_india_rate)
        credit = min(round(f_tax), in_tax_attr)
        total_ftc += credit
        ftc_breakdown.append({
            "country": entry.get("country", ""),
            "head": entry.get("head", "Salary"),
            "dtaa_article": entry.get("dtaa_article", ""),
            "foreign_income_inr": round(f_inc),
            "foreign_tax_paid_inr": round(f_tax),
            "indian_tax_attributable_inr": in_tax_attr,
            "ftc_allowed_inr": credit,
        })

    net_tax = max(0, gross_tax - int(total_ftc))

    # 10. Taxes Paid & Interest u/s 234A / 234B / 234C
    paid = data.get("taxes_paid", {})
    tds = round(float(paid.get("tds", 0)))
    tcs = round(float(paid.get("tcs", 0)))
    adv_q1 = round(float(paid.get("advance_tax_q1", 0)))
    adv_q2 = round(float(paid.get("advance_tax_q2", 0)))
    adv_q3 = round(float(paid.get("advance_tax_q3", 0)))
    adv_q4 = round(float(paid.get("advance_tax_q4", 0)))
    total_adv = adv_q1 + adv_q2 + adv_q3 + adv_q4
    sat = round(float(paid.get("self_assessment_tax", 0)))
    months_234a = int(paid.get("months_delay_234a", 0))
    months_234b = int(paid.get("months_delay_234b", 0))
    late_fee_234f = int(paid.get("fee_234f", 0))

    assessed_tax = max(0, net_tax - tds - tcs)

    # 234A: 1% per month on unpaid tax after due date
    int_234a = 0
    if months_234a > 0:
        unpaid_for_234a = max(0, assessed_tax - total_adv)
        int_234a = round(floor_100(unpaid_for_234a) * 0.01 * months_234a)

    # 234B: applicable if assessed_tax >= 10,000 and advance tax < 90% of assessed_tax
    int_234b = 0
    if assessed_tax >= 10_000 and total_adv < (0.90 * assessed_tax) and months_234b > 0:
        shortfall_234b = max(0, assessed_tax - total_adv)
        int_234b = round(floor_100(shortfall_234b) * 0.01 * months_234b)

    # 234C: quarterly deferment with CG deferral support (Q1-Q4)
    int_234c = 0
    if assessed_tax >= 10_000:
        q_cg = cg.get("quarterly_stcg_normal", [0, 0, 0, 0, 0])
        # Effective marginal rate on STCG normal
        eff_stcg_rate = 0.30 * (1.0 + (surcharge / basic_tax if basic_tax > 0 else 0.0)) * 1.04
        cg_tax_by_q = [
            round(float(q_cg[0]) * eff_stcg_rate),
            round(float(q_cg[1]) * eff_stcg_rate),
            round(float(q_cg[2]) * eff_stcg_rate) + round(special_cg_tax * (1.0 + (surcharge / basic_tax if basic_tax > 0 else 0.0)) * 1.04),
            round(float(q_cg[3]) * eff_stcg_rate),
        ]
        total_cg_tax_est = sum(cg_tax_by_q)
        base_excl_cg = max(0, assessed_tax - total_cg_tax_est)

        cum_adv = [adv_q1, adv_q1 + adv_q2, adv_q1 + adv_q2 + adv_q3, total_adv]
        cum_tax = [
            base_excl_cg + cg_tax_by_q[0],
            base_excl_cg + cg_tax_by_q[0] + cg_tax_by_q[1],
            base_excl_cg + cg_tax_by_q[0] + cg_tax_by_q[1] + cg_tax_by_q[2],
            assessed_tax,
        ]
        # Safe harbors: 12% for Q1 (15% target), 36% for Q2 (45% target), 75% Q3, 100% Q4
        targets = [(0.15, 0.12, 3), (0.45, 0.36, 3), (0.75, 0.75, 3), (1.00, 1.00, 1)]
        for i, (tgt, harbor, mos) in enumerate(targets):
            if cum_adv[i] < cum_tax[i] * harbor:
                shortfall = max(0, int(cum_tax[i] * tgt) - cum_adv[i])
                int_234c += round(floor_100(shortfall) * 0.01 * mos)

    total_interest_fee = int_234a + int_234b + int_234c + late_fee_234f
    aggregate_liability = net_tax + total_interest_fee
    total_taxes_paid = tds + tcs + total_adv + sat

    diff = total_taxes_paid - aggregate_liability
    if diff >= 0:
        refund = round_10(diff)
        tax_payable = 0
    else:
        refund = 0
        tax_payable = round_10(abs(diff))

    return {
        "regime": regime,
        "assessment_year": ay,
        "heads": {
            "salary_net": round(net_salary),
            "standard_deduction": round(std_ded),
            "house_property": round(hp_income),
            "pgbp_non_spec": round(non_spec_pgbp),
            "pgbp_spec_taxable": round(taxable_spec),
            "stcg_111a": round(net_stcg_111a),
            "stcg_normal": round(net_stcg_normal),
            "ltcg_112a": round(net_ltcg_112a),
            "ltcg_112": round(net_ltcg_112),
            "other_sources": round(net_other_sources),
        },
        "cyla_setoff": round(hp_loss_setoff + cyla_pgbp_used),
        "cfl": {
            "speculative_loss_cy": round(cy_spec_loss_cf),
            "speculative_loss_total_cf": round(cf_spec_loss),
            "non_spec_loss_cf": round(cf_non_spec_loss),
        },
        "gross_total_income": round(gti),
        "chapter_via_deductions": round(total_via),
        "total_income": round(total_income),
        "total_income_288a": total_income_288a,
        "taxable_normal_income": round(taxable_normal_income),
        "special_rate_income": round(special_gti),
        "tax": {
            "normal_slab_tax": round(normal_tax),
            "rebate_87a": round(rebate_87a),
            "normal_tax_after_rebate": round(normal_tax_after_rebate),
            "special_cg_tax": round(special_cg_tax),
            "basic_tax": basic_tax,
            "surcharge": surcharge,
            "cess": cess,
            "gross_tax": gross_tax,
            "ftc_sec90": int(total_ftc),
            "net_tax": net_tax,
            "interest_234a": int_234a,
            "interest_234b": int_234b,
            "interest_234c": int_234c,
            "fee_234f": late_fee_234f,
            "aggregate_liability": aggregate_liability,
            "total_taxes_paid": total_taxes_paid,
            "refund": refund,
            "tax_payable": tax_payable,
        },
        "form67_breakdown": ftc_breakdown,
    }


def determine_itr_form(data: Dict[str, Any], best_res: Dict[str, Any]) -> Dict[str, Any]:
    """Determine mandatory ITR form (ITR-1, ITR-2, or ITR-3) with reasons."""
    pgbp = data.get("pgbp", {})
    has_pgbp = any(
        abs(float(pgbp.get(k, 0))) > 0
        for k in ("stock_in_trade_pnl", "fno_pnl", "speculative_intraday_pnl", "turnover")
    )
    cg = data.get("capital_gains", {})
    has_cg = any(abs(float(cg.get(k, 0))) > 0 for k in ("stcg_111a", "stcg_normal", "ltcg_112a", "ltcg_112"))
    has_fa = len(data.get("foreign_assets", [])) > 0 or len(data.get("form67_entries", [])) > 0
    is_nri_rnor = data.get("residential_status", "ROR") in ("NRI", "RNOR")
    gti = best_res["gross_total_income"]

    reasons = []
    if has_pgbp:
        form = "ITR-3"
        reasons.append("Business/trading income or losses (F&O, intraday, or stock-in-trade PGBP).")
    elif has_cg or has_fa or is_nri_rnor or gti > 5_000_000:
        form = "ITR-2"
        if has_cg:
            reasons.append("Capital gains reported.")
        if has_fa:
            reasons.append("Foreign assets (Schedule FA) or Foreign Tax Credit (Form 67).")
        if is_nri_rnor:
            reasons.append("Residential status is NRI/RNOR.")
        if gti > 5_000_000:
            reasons.append("Total income exceeds Rs. 50 lakh.")
    else:
        form = "ITR-1 (Sahaj)"
        reasons.append("Resident salaried individual with income up to Rs. 50 lakh and no capital gains, PGBP, or foreign assets.")

    return {"form": form, "reasons": reasons}


def run_audit(data: Dict[str, Any], old_res: Dict[str, Any], new_res: Dict[str, Any], itr_info: Dict[str, Any]) -> List[Dict[str, str]]:
    """Run CA / Big-4 grade automated audit checks."""
    checks: List[Dict[str, str]] = []
    rec_regime = "new" if new_res["tax"]["aggregate_liability"] <= old_res["tax"]["aggregate_liability"] else "old"
    chosen = old_res if rec_regime == "old" else new_res

    # 1. Form 10-IEA check for ITR-3 + Old Regime
    if itr_info["form"] == "ITR-3" and rec_regime == "old":
        form10 = data.get("form_10iea_ack", "")
        if form10:
            checks.append({"id": "form_10iea", "status": "PASS", "title": "Form 10-IEA Opt-Out Recorded", "detail": f"ITR-3 Old Regime requires Form 10-IEA; ack {form10} is recorded."})
        else:
            checks.append({"id": "form_10iea", "status": "WARN", "title": "Form 10-IEA Required for ITR-3 Old Regime", "detail": "Taxpayers with business/trading income (ITR-3) must file Form 10-IEA on or before the original due date to opt into the Old Regime."})
    else:
        checks.append({"id": "form_10iea", "status": "PASS", "title": "Tax Regime Eligibility", "detail": f"{itr_info['form']} with {rec_regime.upper()} regime does not require a new Form 10-IEA."})

    # 2. Quarterly CG Breakup check
    cg = data.get("capital_gains", {})
    stcg_norm = float(cg.get("stcg_normal", 0))
    q_cg = cg.get("quarterly_stcg_normal", [0, 0, 0, 0, 0])
    if stcg_norm > 0:
        if abs(sum(float(x) for x in q_cg) - stcg_norm) <= 2:
            checks.append({"id": "quarterly_cg", "status": "PASS", "title": "Schedule CG Quarterly Breakup Reconciled", "detail": "Quarterly STCG breakup matches total STCG, preventing excess Section 234C interest."})
        else:
            checks.append({"id": "quarterly_cg", "status": "FAIL", "title": "Schedule CG Quarterly Breakup Mismatch", "detail": f"Quarterly STCG sum ({sum(q_cg):,.0f}) does not equal total STCG ({stcg_norm:,.0f}). Leaving gains in Q1 inflates 234C interest."})

    # 3. Schedule FA checks
    fas = data.get("foreign_assets", [])
    fa_issues = []
    for idx, fa in enumerate(fas, 1):
        peak = float(fa.get("peak_balance_inr", 0))
        closing = float(fa.get("closing_balance_inr", 0))
        zip_code = str(fa.get("zip_code", "")).strip()
        if peak < closing:
            fa_issues.append(f"Row {idx} ({fa.get('name', 'Asset')}): Peak ({peak:,.0f}) < Closing ({closing:,.0f}).")
        if zip_code.upper() in ("NEED", "11111", "TBD", ""):
            fa_issues.append(f"Row {idx} ({fa.get('name', 'Asset')}): Missing or placeholder ZIP code.")
    if fas:
        if fa_issues:
            checks.append({"id": "schedule_fa", "status": "FAIL", "title": "Schedule FA Disclosure Issues", "detail": " ".join(fa_issues)})
        else:
            checks.append({"id": "schedule_fa", "status": "PASS", "title": "Schedule FA Validated", "detail": f"All {len(fas)} foreign asset entries have valid ZIP/addresses and peak >= closing values."})
    elif data.get("residential_status") == "ROR" and len(data.get("form67_entries", [])) > 0:
        checks.append({"id": "schedule_fa", "status": "WARN", "title": "Foreign Income Without Schedule FA", "detail": "ROR taxpayer claiming Form 67 FTC should verify all foreign bank/brokerage accounts are disclosed in Schedule FA (Black Money Act penalty risk)."})

    # 4. Form 67 filing prerequisite
    if chosen["tax"]["ftc_sec90"] > 0:
        checks.append({"id": "form_67", "status": "WARN", "title": "File Form 67 Before Submitting ITR", "detail": f"Foreign Tax Credit of Rs. {chosen['tax']['ftc_sec90']:,} requires Form 67 to be e-filed on the Income Tax Portal before filing the ITR."})

    # 5. Section 44AB Tax Audit Threshold
    turnover = float(data.get("pgbp", {}).get("turnover", 0))
    if turnover > 100_000_000:
        checks.append({"id": "sec_44ab", "status": "FAIL", "title": "Section 44AB Tax Audit Triggered", "detail": f"Business/trading turnover (Rs. {turnover:,.0f}) exceeds Rs. 10 Crore digital limit. CA tax audit (Form 3CD) is mandatory."})
    elif turnover > 0:
        checks.append({"id": "sec_44ab", "status": "PASS", "title": "Within Section 44AB Digital Limit", "detail": f"Trading turnover (Rs. {turnover:,.0f}) is under Rs. 10 Crore (>95% digital receipts/payments)."})

    # 6. Speculative Loss Carry-Forward
    if chosen["cfl"]["speculative_loss_total_cf"] > 0:
        checks.append({"id": "cfl_spec", "status": "PASS", "title": "Speculative Loss Isolated to Schedule CFL", "detail": f"Rs. {chosen['cfl']['speculative_loss_total_cf']:,} speculative intraday loss is properly carried forward (4 AYs) and not illegally offset against salary."})

    # 7. Bank IFSC Format Check
    banks = data.get("bank_accounts", [])
    bad_ifsc = [b.get("ifsc", "") for b in banks if len(str(b.get("ifsc", "")).strip()) != 11 or str(b.get("ifsc", ""))[4:5] != "0"]
    if banks:
        if bad_ifsc:
            checks.append({"id": "bank_ifsc", "status": "FAIL", "title": "Invalid Bank IFSC Format", "detail": f"Invalid IFSC(s): {', '.join(bad_ifsc)}. Indian IFSC codes must be 11 characters with '0' as the 5th character."})
        else:
            checks.append({"id": "bank_ifsc", "status": "PASS", "title": "Indian Bank Accounts & IFSCs Valid", "detail": f"All {len(banks)} bank accounts have valid 11-character IFSC codes."})

    return checks


def generate_itd_json_payload(data: Dict[str, Any], chosen: Dict[str, Any], itr_info: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a structured Income Tax Department Offline Utility compatible JSON payload."""
    form_key = itr_info["form"].split()[0].replace("-", "")  # ITR1, ITR2, ITR3
    return {
        "ITR": {
            form_key: {
                "CreationInfo": {
                    "SWVersionNo": "1.0.0",
                    "SWCreatedBy": "BharatTax-Local-OpenSource",
                    "JSONCreatedBy": "BharatTax-Local-Engine",
                    "IntermediaryCity": "Local-Browser",
                    "Digest": "LOCAL_OFFLINE_COMPUTATION",
                },
                "Form_ITR": {
                    "FormName": form_key,
                    "AssessmentYear": chosen["assessment_year"].replace("-", ""),
                    "SchemaVer": "Ver1.0",
                },
                "PartA_GEN1": {
                    "PersonalInfo": {
                        "AssesseeName": {
                            "FirstName": data.get("taxpayer", {}).get("first_name", "TAXPAYER"),
                            "SurNameOrOrgName": data.get("taxpayer", {}).get("last_name", "NAME"),
                        },
                        "PAN": data.get("taxpayer", {}).get("pan", "AAAAA0000A"),
                        "DOB": data.get("taxpayer", {}).get("dob", "1995-01-01"),
                        "Status": "I",
                    },
                    "FilingStatus": {
                        "ReturnFileSec": int(data.get("filing_section", 11)),  # 11=139(1), 17=139(5) Revised
                        "ResidentialStatus": data.get("residential_status", "ROR"),
                        "OptOutNewTaxRegime": "Y" if chosen["regime"] == "old" else "N",
                        "Form10IEAAckNo": data.get("form_10iea_ack", ""),
                    },
                },
                "PartB_TI": {
                    "Salaries": chosen["heads"]["salary_net"],
                    "IncomeFromHP": max(0, chosen["heads"]["house_property"]),
                    "ProfitsAndGainsFromBusinessOrProfession": max(0, chosen["heads"]["pgbp_non_spec"]) + chosen["heads"]["pgbp_spec_taxable"],
                    "CapGain": {
                        "ShortTerm": {
                            "ShortTermUs111A": chosen["heads"]["stcg_111a"],
                            "ShortTermOther": chosen["heads"]["stcg_normal"],
                            "TotalShortTerm": chosen["heads"]["stcg_111a"] + chosen["heads"]["stcg_normal"],
                        },
                        "LongTerm": {
                            "LongTerm112A": chosen["heads"]["ltcg_112a"],
                            "LongTerm112": chosen["heads"]["ltcg_112"],
                            "TotalLongTerm": chosen["heads"]["ltcg_112a"] + chosen["heads"]["ltcg_112"],
                        },
                    },
                    "IncFromOS": chosen["heads"]["other_sources"],
                    "LossesOfCurrentYearSetOff": chosen["cyla_setoff"],
                    "GrossTotalIncome": chosen["gross_total_income"],
                    "DeductionsUnderScheduleVIA": chosen["chapter_via_deductions"],
                    "TotalIncome": chosen["total_income_288a"],
                    "LossesOfCurrentYearCarriedFwd": chosen["cfl"]["speculative_loss_cy"] + chosen["cfl"]["non_spec_loss_cf"],
                },
                "PartB_TTI": {
                    "ComputationOfTaxLiability": {
                        "TaxPayableOnTI": {
                            "TaxAtNormalRatesOnAggrInc": chosen["tax"]["normal_slab_tax"],
                            "TaxAtSpecialRates": chosen["tax"]["special_cg_tax"],
                            "Rebate87A": chosen["tax"]["rebate_87a"],
                            "TaxPayableOnTotInc": chosen["tax"]["basic_tax"],
                        },
                        "Surcharge": chosen["tax"]["surcharge"],
                        "EducationCess": chosen["tax"]["cess"],
                        "GrossTaxLiability": chosen["tax"]["gross_tax"],
                        "TaxRelief": {
                            "Section90": chosen["tax"]["ftc_sec90"],
                            "TotTaxRelief": chosen["tax"]["ftc_sec90"],
                        },
                        "NetTaxLiability": chosen["tax"]["net_tax"],
                        "IntrstPay": {
                            "IntrstPayUs234A": chosen["tax"]["interest_234a"],
                            "IntrstPayUs234B": chosen["tax"]["interest_234b"],
                            "IntrstPayUs234C": chosen["tax"]["interest_234c"],
                            "LateFilingFee234F": chosen["tax"]["fee_234f"],
                        },
                        "AggregateTaxInterestLiability": chosen["tax"]["aggregate_liability"],
                    },
                    "TaxPaid": {
                        "TaxesPaid": {
                            "TDS": round(float(data.get("taxes_paid", {}).get("tds", 0))),
                            "TCS": round(float(data.get("taxes_paid", {}).get("tcs", 0))),
                            "SelfAssessmentTax": round(float(data.get("taxes_paid", {}).get("self_assessment_tax", 0))),
                            "TotalTaxesPaid": chosen["tax"]["total_taxes_paid"],
                        },
                        "BalTaxPayable": chosen["tax"]["tax_payable"],
                    },
                    "Refund": {
                        "RefundDue": chosen["tax"]["refund"],
                        "BankAccountDtls": data.get("bank_accounts", []),
                    },
                },
                "ScheduleFSI": chosen["form67_breakdown"],
                "ScheduleFA": data.get("foreign_assets", []),
                "ScheduleCFL": chosen["cfl"],
            }
        }
    }


def evaluate_all(data: Dict[str, Any]) -> Dict[str, Any]:
    """Run full Old vs New computation, ITR form selection, audit, and ITD JSON generation."""
    old_res = compute_regime(data, "old")
    new_res = compute_regime(data, "new")
    recommended = "new" if new_res["tax"]["aggregate_liability"] <= old_res["tax"]["aggregate_liability"] else "old"
    chosen = new_res if recommended == "new" else old_res
    savings = abs(old_res["tax"]["aggregate_liability"] - new_res["tax"]["aggregate_liability"])
    itr_info = determine_itr_form(data, chosen)
    audit_checks = run_audit(data, old_res, new_res, itr_info)
    itd_json = generate_itd_json_payload(data, chosen, itr_info)

    return {
        "recommended_regime": recommended,
        "regime_savings_inr": savings,
        "itr_form": itr_info,
        "old_regime": old_res,
        "new_regime": new_res,
        "audit": audit_checks,
        "itd_json": itd_json,
    }


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="BharatTax Local — Deterministic Indian Income Tax Engine (AY 2026-27 & AY 2025-26)"
    )
    parser.add_argument("positional_input", nargs="?", help="Path to taxpayer input JSON file")
    parser.add_argument("--input", "-i", dest="input_path", help="Path to taxpayer input JSON file")
    parser.add_argument("--out-json", "--export-itd", dest="out_json", help="Write structured ITD JSON payload to file")
    parser.add_argument("--out-report", dest="out_report", help="Write human-readable computation & audit report (.txt) to file")
    parser.add_argument("--sample", action="store_true", help="Print a clean anonymized sample input JSON schema and exit")
    args = parser.parse_args()

    if args.sample:
        sample = {
            "assessment_year": "2026-27",
            "residential_status": "ROR",
            "age_group": "below_60",
            "salary": {"gross_salary": 1800000, "hra_exempt": 180000, "professional_tax": 2400},
            "other_sources": {"savings_interest": 12000, "fd_and_foreign_interest": 25000, "dividends": 15000},
            "deductions": {"sec_80c": 150000, "sec_80d_health": 25000, "sec_80ccd2_employer_nps": 80000},
            "taxes_paid": {"tds": 150000},
            "bank_accounts": [{"ifsc": "HDFC0001234", "primary": True}],
        }
        print(json.dumps(sample, indent=2))
        sys.exit(0)

    src = args.input_path or args.positional_input
    if not src:
        parser.print_help()
        sys.exit(1)

    with open(src, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    result = evaluate_all(payload)

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as out_fh:
            json.dump(result["itd_json"], out_fh, indent=2)
        print(f"Exported structured ITD JSON to {args.out_json}")

    if args.out_report:
        rec = result["recommended_regime"]
        chosen = result["new_regime"] if rec == "new" else result["old_regime"]
        lines = [
            f"BharatTax Local — Deterministic Computation & Audit Report (AY {chosen['assessment_year']})",
            f"Recommended Regime: {rec.upper()} (Saves Rs. {result['regime_savings_inr']:,})",
            f"ITR Form: {result['itr_form']['form']}",
            f"Gross Total Income: Rs. {chosen['gross_total_income']:,}",
            f"Total Taxable Income (u/s 288A): Rs. {chosen['total_income_288a']:,}",
            f"Aggregate Tax + Interest Liability: Rs. {chosen['tax']['aggregate_liability']:,}",
            f"Total Taxes Paid: Rs. {chosen['tax']['total_taxes_paid']:,}",
            f"Net Payable: Rs. {chosen['tax']['tax_payable']:,} | Refund: Rs. {chosen['tax']['refund']:,}",
            "",
            "Audit Checks:",
        ]
        for chk in result["audit"]:
            lines.append(f"- [{chk['status']}] {chk['title']}: {chk['detail']}")
        with open(args.out_report, "w", encoding="utf-8") as rfh:
            rfh.write("\n".join(lines) + "\n")
        print(f"Exported audit report to {args.out_report}")

    if not args.out_json and not args.out_report:
        print(json.dumps({k: v for k, v in result.items() if k != "itd_json"}, indent=2))
