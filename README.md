
## 🎬 24-Second Product Demo (v3.0 — Zero Uploads)

![BharatTax Local v3.0 Interactive Demo](assets/demo.gif)

### 🔥 What's New in v3.0
- **Live Zero-Network Privacy Proof (`privacyGuard`)**: Instruments `fetch()` & `XMLHttpRequest` at boot to prove `0 Bytes Uploaded` in real time.
- **Old vs. New Regime Breakeven Engine + Budget 2025 Windfall**: Shows the exact deduction rupee threshold where Old beats New, plus your exact AY 2026–27 vs AY 2025–26 savings.
- **Live What-If Tax Simulator**: Interactive sliders for Employer NPS u/s 80CCD(2) (allowed in New Regime!) and Old Regime deductions.
- **One-Click Zero-PII Shareable Scorecard PNG**: Generates a dark-mode social card (hiding Name, PAN, and Salary) ready to share on Reddit, X, or LinkedIn.
- **Native Client-Side `.xlsx`/`.xls` Broker Parser**: Drop Zerodha, Groww, Upstox, or AngelOne Tax P&L workbooks directly in the browser via SheetJS.

<p align="center">
  <img src="assets/social-preview.png" alt="BharatTax Local — 100% Browser-Native Indian Income Tax Engine & AI Skill" width="100%" />
</p>

<h1 align="center">BharatTax Local v3.0</h1>

<p align="center">
  <strong>100% Local-First Indian Income Tax Engine, Browser Web App & Cross-Platform AI Skill (AY 2026-27 & AY 2025-26)</strong>
</p>

<p align="center">
  <a href="web/index.html"><strong>Web App (Zero Servers)</strong></a> &nbsp;•&nbsp;
  <a href="skills/india-tax-copilot/SKILL.md"><strong>AI Skill (SKILL.md)</strong></a> &nbsp;•&nbsp;
  <a href="engine/tax_engine.py"><strong>Python Engine</strong></a> &nbsp;•&nbsp;
  <a href="docs/LAUNCH_KIT.md"><strong>Launch Kit</strong></a> &nbsp;•&nbsp;
  <a href="SECURITY.md"><strong>Security & Privacy</strong></a>
</p>

---

## Why BharatTax Local Beats Cloud Filing Portals

Cloud tax portals charge ₹1,500–₹7,000+ for Capital Gains, F&O, and Foreign RSUs—and require uploading your Form 16, AIS, PAN, and bank details to third-party servers. **BharatTax Local** runs **100% inside your browser's RAM (0 bytes uploaded)** with deterministic Finance Act 2025/2024 math and exports ready-to-validate ITD JSON locally.

| Capability | BharatTax Local v3.0 | Cloud Filing Portals (e.g. ClearTax) |
| :--- | :--- | :--- |
| **Data Privacy** | **RAM-Only by default (0 bytes uploaded)** | Uploads Form 16, AIS & PAN to cloud servers |
| **Pricing (ITR-1/2/3/4 + FA)** | **₹0 Free & Open Source (MIT)** | ₹1,500 – ₹7,000+ for CG / F&O / Foreign plans |
| **Client-Side File Parsing** | **Zerodha/Groww `.xlsx` (SheetJS)**, **Form 16 PDF (PDF.js)**, **ITD AIS JSON**, **Broker CSV** | Server-side parsing |
| **Minimal Friction** | Toggle only the income modules that apply to you | Multi-page upsell funnels |
| **Cross-Platform AI Skill** | Built-in [`india-tax-copilot`](skills/india-tax-copilot/SKILL.md) (Claude, ChatGPT, Gemini, Grok) | None |
| **ITD Portal Password** | Never requested (exports ITD JSON locally) | Often requests credentials / ERI link |

---

## Cross-Platform AI Skill (`skills/india-tax-copilot/`)

Turn **Claude, ChatGPT, Gemini, or Grok** into a permission-gated Indian CA copilot using the bundled skill folder:

- [`skills/india-tax-copilot/SKILL.md`](skills/india-tax-copilot/SKILL.md) — 5-stage workflow (intake, ITR-1/2/3/4 selection, deterministic math, 12-point audit, portal e-filing)
- [`skills/india-tax-copilot/references/tax-rules-ay2026-27.md`](skills/india-tax-copilot/references/tax-rules-ay2026-27.md) — AY 2026-27 & AY 2025-26 slabs, 87A marginal relief, post-23 Jul 2024 CG rates, surcharge caps, 234A/B/C
- [`skills/india-tax-copilot/references/audit-checklist.md`](skills/india-tax-copilot/references/audit-checklist.md) — 12-point Big-4 / CA pre-filing audit
- [`skills/india-tax-copilot/references/portal-filing-playbook.md`](skills/india-tax-copilot/references/portal-filing-playbook.md) — Form 67, Form 10-IEA, Challan 280, JSON upload & e-Verification
- [`skills/india-tax-copilot/scripts/verify_tax_return.py`](skills/india-tax-copilot/scripts/verify_tax_return.py) — Zero-dependency Python 3 deterministic verifier

---

## Quick Start (Zero Install)

- **Browser Web App:** Open [`web/index.html`](web/index.html) directly in any browser (or deploy via the included GitHub Pages workflow).
- **Python Deterministic Test Suite:** `python3 engine/test_tax_engine.py`

## License & Disclaimer

MIT License — see [`LICENSE`](LICENSE) and [`SECURITY.md`](SECURITY.md).
