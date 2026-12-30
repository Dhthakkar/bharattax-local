# BharatTax Local — Go-Viral Launch Kit

Ready-to-publish launch copy for Reddit, LinkedIn, X (Twitter), and Hacker News (`Show HN`).

## 1. Reddit (`r/IndiaInvestments`, `r/personalfinanceindia`, `r/developersIndia`, `r/IndianStreetBets`)

**Title:** I built a 100% browser-local, open-source Indian Income Tax engine (ITR-1/2/3/4, Zerodha/Groww .xlsx parser, Form 67 & Schedule FA) — 0 bytes uploaded, ₹0 cost

**Body:**
Every tax season, we either pay ₹2,000–₹7,000 to cloud filing portals just because we have F&O, Capital Gains, or US RSUs—or upload our Form 16, AIS, PAN, and bank details to third-party servers.

So I built **BharatTax Local**, a 100% open-source, RAM-only Indian Income Tax engine that runs purely inside your browser (disconnect Wi-Fi after loading and it still works).

**What it does locally (0 bytes leave your device):**
- **Universal Dropzone:** Drop your **Zerodha/Groww `.xlsx` Tax P&L** (SheetJS), **Form 16 PDF** (PDF.js), **ITD AIS JSON**, or **Broker CSV** — parsed purely in browser memory.
- **Deterministic AY 2026-27 (Budget 2025) & AY 2025-26 Math:** ₹0 tax up to ₹12.75L salaried + exact Section 87A marginal relief, post-23 Jul 2024 CG (20% 111A, 12.5% 112A > ₹1.25L, 12.5% 112) + Q1–Q5 234C insulation, ITR-3 speculative intraday loss isolation (4-yr CFL) & 44AB ₹10 Cr check, ITR-4 44ADA/44AD, Schedule FA (Black Money Act safety), and Form 67 DTAA FTC cap.
- **12-Point Big-4 Style Pre-Filing Audit** + **1-click ITD ITR JSON export**
- **Bonus Cross-Platform AI Skill (`india-tax-copilot`):** Drop `skills/india-tax-copilot/` into Claude, ChatGPT, Gemini, or Grok.

Try to break it with your gnarliest tax edge cases and tell me which broker `.xlsx` formats I should add next!

## 2. LinkedIn (Builder & Engineering Visibility Post)

Cloud tax portals ask you to upload your Form 16, AIS, PAN, and brokerage statements—and charge ₹2,000–₹7,000+ if you have Capital Gains, F&O, or foreign RSUs.

I wanted to see if a complete Indian Income Tax engine could run **100% inside the browser with zero backend and zero data leaving the user's machine**.

Today I'm open-sourcing **BharatTax Local v2.1** (MIT License):
- **Zero Servers, RAM-Only by Default:** Open Chrome DevTools → Network tab → 0 bytes uploaded.
- **Client-Side Parsing:** Drag-and-drop Zerodha/Groww `.xlsx` Tax P&L (SheetJS), Form 16 PDFs (PDF.js), and ITD AIS JSON directly in the browser.
- **Deterministic Engine (AY 2026-27 & 2025-26):** ITR-1, ITR-2, ITR-3, ITR-4 (44AD/44ADA), post-23 Jul 2024 CG, 87A marginal relief, 234A/B/C interest, Schedule FA & Form 67 DTAA.
- **Cross-Platform AI Skill (`india-tax-copilot`):** Reusable `SKILL.md` + Python verifier for Claude, ChatGPT, Gemini & Grok.

*(Attach a 30s demo video + DevTools Network tab showing 0 bytes uploaded.)*

## 3. X (Twitter) 5-Tweet Thread

1. Cloud tax portals charge ₹2,000–₹7,000 for F&O, Capital Gains & US RSUs—and store your Form 16, AIS & PAN on their servers. I built an open-source, 100% browser-native Indian Income Tax engine + AI Skill. 0 bytes uploaded. No login. ₹0 forever. 🧵👇
2. Drop your Zerodha/Groww `.xlsx` Tax P&L, Form 16 PDF, or ITD AIS JSON into the browser. SheetJS + PDF.js parse everything locally in RAM—instant Old vs New Regime comparison, dual charts, and a Smart Tax-Saving Optimizer.
3. Handles the painful edge cases: AY 2026-27 ₹0 tax up to ₹12.75L + 87A marginal relief, post-23 Jul 2024 CG + Q1–Q5 234C insulation, intraday speculative loss isolation (4-yr CFL) & 44AB ₹10Cr check, Schedule FA & Form 67 DTAA cap.
4. Ships with `india-tax-copilot` (`skills/india-tax-copilot/SKILL.md`)—a cross-platform AI Skill for Claude, ChatGPT, Gemini & Grok with a zero-dependency Python verifier and 12-point CA audit.
5. Try to break it with your worst tax edge cases—PRs and broker `.xlsx` parsers welcome!

## 4. Hacker News (`Show HN`)

**Title:** Show HN: BharatTax Local – Browser-native Indian tax engine (PDF.js/SheetJS) + AI Skill

Built a zero-backend, RAM-only Indian Income Tax computation, audit, and ITD JSON export tool + cross-platform AI skill. Uses client-side PDF.js (Form 16) and SheetJS (Zerodha/Groww `.xlsx` Tax P&L), deterministic JS/Python parity math (AY 2026-27 & 2025-26), 12-point audit, and a bundled `skills/india-tax-copilot/` skill folder. Feedback on local-first architecture and tax edge cases welcome!
