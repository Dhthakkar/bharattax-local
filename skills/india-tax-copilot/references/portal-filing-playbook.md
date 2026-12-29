# Income Tax Portal E-Filing Playbook (eportal.incometax.gov.in)

Follow this sequence after the 12-point audit passes with zero critical blockers.

## Security Rules for AI Browser Automation & Manual Filing

- **Never type or store passwords in chat**: The taxpayer must sign in manually on `https://eportal.incometax.gov.in` (or via their own browser password manager) and handle Aadhaar OTP / EVC prompts directly.
- **Pause before final Submit**: Any browser agent assisting with portal navigation must stop at the final preview screen and hand over control to the taxpayer to click Submit and enter the e-Verification OTP.

## Step 1: File Form 67 (Only If Claiming Foreign Tax Credit)

1. Log in to `https://eportal.incometax.gov.in`.
2. Go to **e-File -> Income Tax Forms -> File Income Tax Forms**.
3. Search for **Form 67** (Statement of Income from a country or specified territory outside India and Foreign Tax Credit).
4. Select the Assessment Year (e.g., `2026-27`).
5. Fill Part A (Personal Info & Income/Tax details country-wise) and Part B (Refund/Disputed FTC if any), attach foreign tax proof PDF (e.g., 1042-S / foreign brokerage tax statement), and e-verify via Aadhaar OTP or EVC.
6. Download the **Form 67 ARN PDF**. Do not proceed to ITR upload until Form 67 status shows Filed.

## Step 2: File Form 10-IEA (Only If ITR-3 / ITR-4 & Opting Into Old Regime)

1. Go to **e-File -> Income Tax Forms -> File Income Tax Forms -> Form 10-IEA**.
2. Submit and e-verify on or before the original Section 139(1) due date.
3. Record the **Form 10-IEA Acknowledgement Number and Date** into your ITR JSON.

## Step 3: Pay Balance Self-Assessment Tax (If Payable > ₹0)

1. Go to **e-File -> e-Pay Tax -> New Payment -> Income Tax**.
2. Select the Assessment Year and Type of Payment: **Self-Assessment Tax (300)**.
3. Enter Tax + Surcharge + Cess + Interest (234A/B/C) matching your verified computation.
4. Pay via UPI / Net Banking / Debit Card and download the **Challan 280 Receipt**.
5. Record the **7-digit BSR Code**, **5-digit Challan Serial Number**, **Date of Deposit**, and **Amount** into Schedule IT of your ITR JSON.

## Step 4: Upload Validated ITR JSON

1. Go to **e-File -> Income Tax Returns -> File Income Tax Return**.
2. Select Assessment Year (e.g., `2026-27`), Mode of Filing: **Offline**, and Filing Type (`139(1)` Original / `139(5)` Revised).
3. Select the exact ITR Form (`ITR-1`, `ITR-2`, or `ITR-3`) and upload your generated JSON file (validate it first in the official ITD Common Offline Utility if making complex Schedule FA/PGBP disclosures).
4. Confirm portal validation shows **Validation Successful** with zero schema errors.
5. Review the final Tax Computation summary on screen against your local Computation Report (Total Income, Tax Payable, TDS/Challan Credits, Refund/Due = ₹0).

## Step 5: Submit & E-Verify Within 30 Days

1. Click **Proceed to Verification**.
2. Choose **e-Verify Now** using **Aadhaar OTP** (fastest), **Net Banking**, or **Pre-validated Bank/Demat EVC**.
3. Download and archive all four records in a local encrypted folder:
   - `ITR-V / Acknowledgement PDF`
   - `Filed ITR JSON`
   - `Form 67 ARN PDF` (if applicable)
   - `Challan 280 Receipt PDF` (if applicable)
