# 12-Point Big-4 / CA Pre-Filing Return Audit Checklist

Run all 12 checks before uploading any ITR JSON to the Income Tax Portal. Any **CRITICAL** failure must be resolved before filing.

## 1. AIS, TIS & Form 26AS 100% Reconciliation [CRITICAL]

- Verify every TDS entry in Form 26AS and AIS matches Schedule TDS1 / TDS2 / TDS3.
- Confirm every Savings interest, FD interest, and Dividend line in AIS is reported under Income from Other Sources (even small amounts; portal flags mismatches automatically via Section 143(1)).
- Ensure SFT (Specified Financial Transactions) equity/mutual fund sales match Schedule CG gross sale consideration.

## 2. Correct ITR Form Eligibility [CRITICAL]

- Any intraday equity or F&O transaction (even ₹100 turnover or a loss) requires **ITR-3**, never ITR-1 or ITR-2.
- Any foreign asset, foreign bank account, foreign RSU/ESPP, or foreign brokerage CFD held by a Resident & Ordinarily Resident (ROR) requires **ITR-2 or ITR-3**, never ITR-1.

## 3. Section 44AB Tax Audit Threshold [CRITICAL]

- Compute F&O turnover as the sum of absolute profits and absolute losses per scrip/contract (per ICAI Guidance Note), plus premium received on option sales where applicable.
- If digital turnover (>95% non-cash) exceeds ₹10 Crore, a Chartered Accountant audit under Section 44AB (Form 3CA/3CB-3CD) is mandatory before filing ITR-3.

## 4. Form 10-IEA Verification (ITR-3 Old Regime) [CRITICAL]

- If filing ITR-3 and opting for the Old Tax Regime, confirm **Form 10-IEA** is filed on or before the original Section 139(1) due date and its Acknowledgement Number + Date are entered in Part A-GEN.

## 5. Schedule CYLA, BFLA & CFL Loss Set-Off Hygiene [CRITICAL]

- Confirm Speculative (Intraday) loss is NOT set off against Salary, F&O, Capital Gains, or Other Sources.
- Confirm Non-Speculative (F&O) business loss is NOT set off against Salary.
- Confirm Short-Term Capital Loss offsets STCG/LTCG, while Long-Term Capital Loss offsets ONLY LTCG.
- Confirm unabsorbed losses are entered in Schedule CFL with exact Assessment Year to preserve 4-year (speculative) / 8-year (non-speculative & CG) carry-forward.

## 6. Capital Gains Quarterly Breakup (Q1 to Q5) [WARNING]

- Check that the sum of Q1 (up to Jun 15), Q2 (Jun 16 - Sep 15), Q3 (Sep 16 - Dec 15), Q4 (Dec 16 - Mar 15), and Q5 (Mar 16 - Mar 31) equals total taxable STCG/LTCG.
- Proper quarterly allocation prevents overcharged Section 234C interest.

## 7. Section 87A Rebate & Special-Rate Segregation [CRITICAL]

- Verify that Section 87A rebate is NOT claimed against STCG u/s 111A (20%), LTCG u/s 112A (12.5%), or LTCG u/s 112 (12.5%).
- Verify Marginal Relief calculation when Resident Normal Income is just above ₹12,00,000 (AY 2026-27) or ₹7,00,000 (AY 2025-26).

## 8. Schedule FA (Foreign Assets) Completeness [CRITICAL FOR ROR]

- Reporting period is the **Calendar Year** (Jan 1 to Dec 31 preceding the AY), NOT the Indian Financial Year.
- Report foreign bank accounts (Table A1), foreign custodial/brokerage accounts (Table A2), and foreign equity/debt holdings/RSUs/CFDs (Table A3).
- Verify exact entity address and real postal/ZIP code (never use `999999` or blank placeholders).
- Verify **Peak Balance >= Closing Balance** for every row.
- Convert foreign currency using **SBI Telegraphic Transfer (TT) Buying Rate** on the relevant date (peak date / closing date / transaction date).
- Non-disclosure attracts a ₹10,00,000 penalty per year under the Black Money Act, 2015.

## 9. Form 67 & Foreign Tax Credit (DTAA) [CRITICAL IF FTC CLAIMED]

- Verify **Form 67** is e-filed BEFORE filing the ITR, and retain the Form 67 ARN.
- Confirm FTC under Section 90/91 for each country is capped at `min(Foreign Tax Paid, Indian Tax attributable to that Foreign Income)`.
- Confirm Schedule FSI and Schedule TR totals match Form 67 to the rupee.

## 10. Bank Account, IFSC & Refund Pre-Validation [CRITICAL]

- Validate every bank IFSC matches `^[A-Z]{4}0[A-Z0-9]{6}$` (11 characters, 5th character is `0`).
- Confirm at least one active, PAN-linked, pre-validated bank account is selected for refund credit.

## 11. Zero Net Payable & Challan 280 Verification [CRITICAL]

- If Net Tax + Interest (234A/B/C) > ₹0, pay Self-Assessment Tax via e-Pay Tax (Challan 280) BEFORE uploading the ITR JSON.
- Enter exact 7-digit BSR Code, 5-digit Challan Serial Number, Deposit Date, and Amount in Schedule IT so Net Tax Payable becomes ₹0.

## 12. Filing Section & Revision Metadata [CRITICAL]

- Verify filing section: `139(1)` (On-time), `139(4)` (Belated), or `139(5)` (Revised).
- For a Revised Return (`139(5)`), verify the Original Acknowledgement Number (15 digits) and Original Filing Date are entered accurately.
