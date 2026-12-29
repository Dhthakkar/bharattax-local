# BharatTax Local v2 (`bharattax-local`)

**100% Local-First Indian Income Tax Platform, Deterministic Engine & Cross-Platform AI Skill (AY 2026-27 & AY 2025-26).**

- **Web App (Zero Servers, Browser-Native):** [`web/index.html`](web/index.html)
- **Cross-Platform AI Skill (`india-tax-copilot`):** [`skills/india-tax-copilot/SKILL.md`](skills/india-tax-copilot/SKILL.md) (works in Claude, ChatGPT, Gemini & Grok)
- **Deterministic Python Engine:** [`engine/tax_engine.py`](engine/tax_engine.py) & [`engine/test_tax_engine.py`](engine/test_tax_engine.py)

---

## Why BharatTax Local v2 Beats Cloud Filing Portals

| Capability | BharatTax Local v2 | Cloud Filing Portals (e.g. ClearTax) |
| :--- | :--- | :--- |
| **Data Privacy** | **100% Local RAM-Only** (0 bytes uploaded) | Uploads Form 16, AIS & PAN to cloud servers |
| **Pricing (ITR-1/2/3/4 + FA)** | **₹0 Free & Open Source (MIT)** | ₹1,500 – ₹7,000+ for CG / F&O / Foreign plans |
| **Client-Side Document Parsing** | Form 16 PDF (PDF.js), ITD AIS JSON, Broker CSV | Server-side parsing |
| **Minimal Inputs** | Progressive module toggles (only what applies) | Multi-page upsell funnels |
| **AI Copilot Skill** | Built-in [`india-tax-copilot`](skills/india-tax-copilot/) skill | None |
| **ITD Portal Password** | Never requested (exports ITD JSON locally) | Often requests credentials or ERI access |

---

## Where Is the AI Skill? (`skills/india-tax-copilot/`)

Everything for the cross-platform AI tax copilot lives inside [`skills/india-tax-copilot/`](skills/india-tax-copilot/):

- [`skills/india-tax-copilot/SKILL.md`](skills/india-tax-copilot/SKILL.md) — Core 5-stage workflow (permission-gated intake, ITR form & regime selection, deterministic verification, 12-point audit, portal e-filing)
- [`skills/india-tax-copilot/references/tax-rules-ay2026-27.md`](skills/india-tax-copilot/references/tax-rules-ay2026-27.md) — Finance Act 2025 & 2024 slabs, 87A marginal relief, post-23 Jul 2024 CG rates, surcharge caps, 234A/B/C
- [`skills/india-tax-copilot/references/audit-checklist.md`](skills/india-tax-copilot/references/audit-checklist.md) — 12-point Big-4 / CA pre-filing audit
- [`skills/india-tax-copilot/references/portal-filing-playbook.md`](skills/india-tax-copilot/references/portal-filing-playbook.md) — Form 67, Form 10-IEA, Challan 280, JSON upload & e-Verification guide
- [`skills/india-tax-copilot/scripts/verify_tax_return.py`](skills/india-tax-copilot/scripts/verify_tax_return.py) — Standalone Python 3 verification engine (zero dependencies)

### Quick Setup for Any AI Platform

- **Gemini / Claude:** Import the `skills/india-tax-copilot/` folder directly as a skill.
- **ChatGPT / Grok:** Upload `SKILL.md` and `references/*.md` into a Custom GPT or Project Knowledge base.

---

## Supported Indian Taxpayer Scenarios

1. **Salaried & IT/Tech Employees (`ITR-1` / `ITR-2`)**: AY 2026-27 ₹0 tax up to ₹12.75L (₹75k Std Ded + 87A rebate + marginal relief), Employer NPS 80CCD(2), HRA/80C/80D comparison.
2. **Freelancers, Consultants & Gig Workers (`ITR-4` Sugam)**: Section 44ADA (50% professional presumptive) & Section 44AD (6% digital turnover presumptive).
3. **Active Stock, Intraday & F&O Traders (`ITR-3`)**: Speculative intraday loss isolation (4-year CFL), non-speculative F&O loss rules (never offsets Salary), Section 44AB ₹10 Cr digital turnover check, Form 10-IEA gate.
4. **Cross-Border ROR / RNOR / NRI (`ITR-2` / `ITR-3` + `Form 67`)**: Schedule FA Tables A1/A2/A3 (Calendar Year Jan–Dec, real ZIP & Peak >= Closing validation) and Form 67 DTAA Foreign Tax Credit u/s 90/91.

---

## Run Locally (Zero Install)

- **Web App:** Open [`web/index.html`](web/index.html) directly in any browser (or enable GitHub Pages -> Source: GitHub Actions).
- **Python Test Suite:**
  ```bash
  python3 engine/test_tax_engine.py
  ```

## License

MIT License — see [`LICENSE`](LICENSE) and [`SECURITY.md`](SECURITY.md).
