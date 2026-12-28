# M&A Transaction & Valuation Platform

Interactive investment-banking-style M&A case study evaluating a **hypothetical Salesforce acquisition of HubSpot**. Includes public-filing historicals, editable DCF, CAPM/WACC cross-check, valuation ranges, offer mechanics, simplified merger consequences and downloadable client materials.

> Educational simulation only. No actual offer, transaction or advisory mandate is implied.

## Features
- HubSpot FY2023–FY2025 and Salesforce FY2024–FY2026 reported annual financial history.
- HubSpot nine-month FY2026 interim snapshot, kept separate and not annualised.
- Latest HubSpot cash, short-term investments and shares from 30 September 2026 interim reporting.
- Editable DCF forecast: revenue growth, EBIT margin, D&A, capex and working capital.
- CAPM/WACC build-up and WACC override.
- Enterprise-to-equity bridge and per-share value.
- Trading and precedent EV/EBITDA valuation ranges (illustrative assumptions).
- Offer premium, cash/debt/stock funding and simplified EPS accretion/dilution.
- Streamlit dashboard, football field and DCF sensitivity table.
- Downloadable Excel workbook, PDF advisory report and PowerPoint pitchbook.
- Automated tests and GitHub Actions.

## Run locally (Windows PowerShell)
```powershell
git clone https://github.com/WilliamsDosunmu/ma-transaction-valuation-platform.git
cd ma-transaction-valuation-platform
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```
Run tests: `python -m pytest`. macOS/Linux activation: `source .venv/bin/activate`.

## Data sources
HubSpot FY2025 Form 10-K: https://www.sec.gov/Archives/edgar/data/1404655/000119312526046646/hubs-20251231.htm  
HubSpot Q3 FY2026 Form 10-Q: https://hubspot.gcs-web.com/static-files/2ade97b8-339f-4ed4-b8c5-597a8ba9f29c  
Salesforce FY2026 Form 10-K: https://www.sec.gov/Archives/edgar/data/1108524/000110852426000060/crm-20260131.htm  
See data/source_register.csv for classifications and notes. USD millions unless stated otherwise.

## Assumptions and limitations
Scenario share price, premium, beta, risk-free rate, equity risk premium, WACC override, forecast drivers, multiples, financing and synergies are illustrative. Trading and precedent multiples are not verified observed data. This is not a full three-statement or merger model: purchase accounting, detailed debt schedules, fees, tax attributes and pro forma balance sheet remain future extensions. Replace assumptions with dated and documented inputs before live use.

## Disclaimer
Educational portfolio project only. Not investment, legal, tax or accounting advice.
