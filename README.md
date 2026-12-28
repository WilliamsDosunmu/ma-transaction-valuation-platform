# M&A Transaction & Valuation Platform

Interactive investment-banking-style M&A case study evaluating a **hypothetical Salesforce acquisition of HubSpot**. Includes sourced historical financials, an editable DCF, selected public trading comparables, precedent transaction references, a linked five-year three-statement forecast, purchase price allocation and downloadable client materials.

> Educational simulation only. No actual offer, transaction or advisory mandate is implied.

## Features
- HubSpot FY2023–FY2025 and Salesforce FY2024–FY2026 reported annual financial history.
- HubSpot nine-month FY2025 and FY2026 interim data; LTM financials calculated as FY2025 + 9M FY2026 - 9M FY2025.
- Opening target balance sheet based on HubSpot's 30 September 2026 Form 10-Q.
- Editable DCF forecast, CAPM/WACC build-up, sensitivity analysis and enterprise-to-equity bridge.
- Public trading comparables: selected front-office software CY2027E EV/revenue multiples from Qatalyst Partners' Braze merger proxy analysis (19 October 2026 valuation date).
- Precedent deal reference set covering Slack, Tableau, Marketo and Informatica, with value basis and revenue-period caveats. Only transactions with explicitly reported enterprise value are used in the precedent EV/revenue range.
- Linked five-year target income statement, cash flow statement and balance sheet, with a visible balance-sheet check.
- Illustrative purchase price allocation, deferred tax liability, goodwill residual and finite-lived intangible amortisation schedule.
- Transaction sources & uses with separately funded fees, cash-interest opportunity cost, debt amortisation, stock dilution and a five-year EPS accretion/dilution bridge including synergy ramp, integration costs and PPA amortisation.
- Streamlit dashboard, valuation football field, downloadable Excel workbook, PDF advisory report and PowerPoint pitchbook.
- Automated tests and GitHub Actions.

## Run locally (Windows PowerShell)
Install Python 3.11+ and Git, then run:
```powershell
git clone https://github.com/WilliamsDosunmu/ma-transaction-valuation-platform.git
cd ma-transaction-valuation-platform
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
Run tests:
```powershell
python -m pytest
```
macOS/Linux virtual environment activation: `source .venv/bin/activate`.

## Data sources and dating
- HubSpot FY2025 Form 10-K: https://www.sec.gov/Archives/edgar/data/1404655/000119312526046646/hubs-20251231.htm
- HubSpot Q3 FY2026 Form 10-Q: https://www.sec.gov/Archives/edgar/data/1404655/000119312526447363/hubs-20260930.htm
- Salesforce FY2026 Form 10-K: https://www.sec.gov/Archives/edgar/data/1108524/000110852426000060/crm-20260131.htm
- Selected trading comps: Qatalyst Partners analysis in Braze merger proxy, share prices and CY2027E consensus estimates as of 19 October 2026: https://archive.fast-edgar.com/20261130/AK25GQ2CZZ22MZFK22932Z42DBI9ZC22Z282/
- Precedent deal source links are recorded deal-by-deal in `data/precedent_transactions.csv`.
- Opening balance-sheet source and classification details are in `data/opening_balance_sheet.csv` and `data/source_register.csv`.

All monetary values are USD millions unless stated otherwise.

## Modelling assumptions and limitations
Share price, premium, forecast growth/margins, D&A, capex, working capital, stock-based compensation, WACC override, funding mix, synergies, integration costs and PPA fair values/useful lives are scenario assumptions. Public comp multiples are forward EV/revenue multiples and should not be compared mechanically with historical EV/EBITDA. Precedent reference-year revenue is not always announcement-date LTM; deal values also differ in whether they represent enterprise value, equity value or cash consideration. The PPA assumes no tax basis step-up and recognises a deferred tax liability on assumed fair-value step-ups.

The three-statement model uses aggregated 'other net assets' and 'net depreciable operating assets' lines; it does not separately forecast lease liabilities, deferred revenue cohorts, deferred commissions, share repurchases, stock-based compensation dilution, foreign exchange or detailed tax attributes. The five-year EPS bridge is simplified and is not a complete merger model. A full combined-company pro forma balance sheet is intentionally not shown because a verified acquirer balance sheet on a matching acquisition date is not included; no acquirer balance-sheet values are fabricated. Transaction sources & uses and target-side acquisition accounting are presented separately. Replace assumptions with dated and independently verified inputs before live use.

## Current scope boundary\nThe model now includes a five-year merger financing and EPS schedule, but it is not yet an institutional-grade fully integrated merger model. To complete a combined pro forma balance sheet, the analyst must add a dated, verified Salesforce balance sheet and map its line items to HubSpot's acquisition-date balance sheet, then layer in purchase accounting, debt issuance, cash consideration, stock issuance, transaction fees and tax effects. Detailed lease, deferred revenue, deferred commission, stock-compensation dilution and tax schedules also require additional source data and assumptions.\n\n## Deploy the live dashboard

The repository includes a Render Blueprint (`render.yaml`) for a hosted Streamlit deployment. Open [Deploy to Render](https://render.com/deploy?repo=https://github.com/WilliamsDosunmu/ma-transaction-valuation-platform), sign in to Render, and approve creation of the web service from this repository. Render builds with `pip install -r requirements.txt` and starts the dashboard with `streamlit run app.py`. The free service may sleep when inactive and can take a short time to wake. You can also deploy from [Streamlit Community Cloud](https://share.streamlit.io/) by selecting this repository, branch `main`, and main file `app.py`.

## Data sources

- Salesforce Q3 FY2027 Form 10-Q, balance sheet as at 31 October 2026: `data/acquirer_opening_balance_sheet.csv`.
- HubSpot Q3 FY2026 Form 10-Q, balance sheet as at 30 September 2026: `data/opening_balance_sheet.csv`.
- Source URLs, reporting dates, classifications and mapping notes are stored with the data rows.

## Disclaimer
Educational portfolio project only. Not investment, legal, tax or accounting advice.
