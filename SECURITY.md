# Security & Privacy Policy

## Local-First Security Architecture

BharatTax Local is engineered with a strict **Zero-Backend, Local-First** architecture:

1. **No Server Transmission**: The web application (`web/index.html`) executes 100% of file parsing, tax calculations, 12-point return audits, and JSON generation locally inside your browser's JavaScript runtime. No taxpayer data is ever sent to any API, analytics service, or third-party server.
2. **No Credential Storage**: Neither the web app nor the `india-tax-copilot` skill ever asks for, stores, or transmits your Income Tax Portal password, PAN credentials, bank login, or Aadhaar OTP.
3. **Ephemeral Browser Storage**: Session state is stored strictly in your browser's local storage (optional) and can be permanently erased in one click using **Wipe Local Session**.
4. **Zero-Dependency Python Engine**: `engine/tax_engine.py` uses only Python 3's standard library so you can audit every single line of code before running it locally.

## Reporting a Vulnerability or Tax Calculation Bug

If you discover a security issue or an Income Tax Act calculation discrepancy, please open a GitHub Issue with an **anonymized** test case (never attach real PANs, Form 16s, AIS JSONs, or bank statements to public issues).
