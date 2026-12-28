# M&A Transaction & Valuation Platform

A reproducible, interactive investment-banking-style M&A case study. The worked example models a **hypothetical Salesforce (NYSE: CRM) acquisition of HubSpot (NYSE: HUBS)**. It is an educational simulation, not a report of an actual offer or transaction.

## What it does
- DCF valuation using unlevered free cash flow, WACC and terminal growth.
- Public trading comparables and precedent transaction valuation.
- Enterprise-to-equity bridge and offer-premium analysis.
- Illustrative EPS accretion/dilution with funding and synergies.
- WACC / terminal-growth sensitivity analysis.
- Interactive Streamlit dashboard and CSV exports.
- Input validation and automated unit tests.

## Quick start
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Run tests: `python -m pytest`

## Project structure
```
app.py
config/assumptions.json
data/illustrative_financials.csv
docs/ methodology.md
src/ma_valuation/
  dcf.py | multiples.py | transaction.py | model.py
tests/
```

## Case-study assumptions and data integrity
The included financial figures, share counts, market values, comparable-company multiples, transaction multiples and deal assumptions are **synthetic teaching inputs**. They are not actual reported Salesforce or HubSpot financial results, market quotes, analyst estimates, transaction terms or investment recommendations. The platform deliberately labels them illustrative to make the project runnable offline and reproducible.

For a live investment-banking analysis, replace the inputs with sourced, date-stamped figures from company filings (SEC EDGAR), investor-relations materials and permitted market-data sources. Record units, currency, fiscal period, retrieval date, URL and any normalisation. Do not mix reported facts and analyst assumptions.

## Methodology
See [docs/methodology.md](docs/methodology.md) and [docs/data_dictionary.md](docs/data_dictionary.md). Model calculations are transparent and intentionally simplified for learning; they are not a substitute for a full three-statement model, diligence or professional advice.

## Limitations
- No live market-data API is called; the app runs offline from included CSV/JSON inputs.
- Precedent transaction multiples are illustrative placeholders, not a verified deal database.
- Accretion/dilution is a simplified annualised EPS bridge; excludes purchase accounting, financing fees, tax attributes, share-based compensation and complex dilution.
- DCF outputs are highly sensitive to assumptions.

## Disclaimer
Educational portfolio project only. Not investment, legal, tax or accounting advice. No actual offer, mandate or client engagement is implied.
