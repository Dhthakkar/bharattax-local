# BharatTax Local (`bharattax-local`)

**100% Local-First Indian Income Tax Engine, Browser Web App & Cross-Platform AI Skill (AY 2026-27 & AY 2025-26).**

Zero servers. Zero cloud uploads. Zero tracking. Every calculation, AIS/Broker CSV parse, Schedule FA/Form 67 DTAA check, 12-point Big-4 return audit, and ITD ITR-1/2/3 JSON export runs locally in your browser or local Python CLI.

## Why BharatTax Local?

- **Privacy by Architecture**: Your Form 16, AIS JSON, broker tax P&L, foreign brokerage statements, and bank details never touch an external server.
- **Deterministic Tax Engine (Python + JS Parity)**: Exact Finance Act 2025 (AY 2026-27) and Finance Act 2024 (AY 2025-26) slabs, Section 87A rebate + marginal relief (₹0 tax up to ₹12.75L salaried in AY 2026-27), post-23 Jul 2024 Capital Gains (20% 111A, 12.5% 112A > ₹1.25L, 12.5% 112), surcharge caps & marginal relief, Section 234A/B/C interest with Rule 119A ₹100 floor, and Section 90/91 DTAA Foreign Tax Credit.
- **Built for Real Indian Taxpayers**:
  - Salaried & IT/Tech employees (`ITR-1` / `ITR-2`)
  - Active Intraday, F&O & MTF traders (`ITR-3`, Section 44AB ₹10 Cr digital turnover check, Schedule CFL 4-year speculative loss isolation, Form 10-IEA gate)
  - Cross-border ROR/NRI taxpayers (`Schedule FA` A1/A2/A3, `Schedule FSI/TR`, `Form 67` DTAA)
- **Cross-Platform AI Skill (`india-tax-copilot`)**: Drop `skills/india-tax-copilot/` into Claude, ChatGPT, Gemini, or Grok to turn any frontier AI into a rigorous, permission-gated Indian tax copilot.

## Repository Structure

```text
bharattax-local/
├── web/
│   └── index.html                     # Single-file local-first browser app (GitHub Pages ready)
├── engine/
│   ├── tax_engine.py                  # Deterministic Python 3 tax engine (zero dependencies)
│   └── test_tax_engine.py             # Automated unit test suite
├── skills/
│   └── india-tax-copilot/             # Cross-platform AI Skill (Claude / ChatGPT / Gemini / Grok)
│       ├── SKILL.md
│       ├── references/
│       │   ├── tax-rules-ay2026-27.md
│       │   ├── audit-checklist.md
│       │   └── portal-filing-playbook.md
│       └── scripts/
│           └── verify_tax_return.py
├── .github/
│   └── workflows/
│       └── deploy-pages.yml           # Auto-deploy web/index.html to GitHub Pages
├── SECURITY.md
├── LICENSE                            # MIT License
└── README.md
```

## Quick Start

### 1. Run the Browser Web App Locally (Zero Install)

Open `web/index.html` directly in Chrome, Safari, Edge, or Firefox. Disconnect from Wi-Fi after loading if you want an air-gapped session.

### 2. Run the Python Deterministic Engine & Test Suite

```bash
python3 engine/test_tax_engine.py
```

### 3. Use the `india-tax-copilot` AI Skill

- **Claude / Gemini / Agentic IDEs**: Load `skills/india-tax-copilot/` as a skill folder.
- **ChatGPT / Grok**: Upload `skills/india-tax-copilot/SKILL.md`, `references/*.md`, and `scripts/verify_tax_return.py` into a Custom GPT / Project Knowledge base.

### 4. Deploy Your Own Free GitHub Pages Site

Push this repository to GitHub and enable **Settings -> Pages -> Source: GitHub Actions**. The included `.github/workflows/deploy-pages.yml` automatically publishes `web/index.html`.

## Disclaimer

BharatTax Local is an open-source educational and tax-preparation utility. Always cross-verify your generated ITR JSON against the official Income Tax Department Offline Utility and consult a qualified Chartered Accountant for complex scrutiny, transfer pricing, or Section 44AB tax audit filings.
