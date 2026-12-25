# M&A Transaction & Valuation Platform

A reproducible financial-analysis toolkit for evaluating mergers and acquisitions. The project is designed to bring together company financials, trading comparables, precedent transactions, DCF valuation and transaction analysis in one documented workflow.

> **Status:** Initial project scaffold. No valuation outputs or investment conclusions have been generated yet.

## Objectives
- Build a clean, auditable company financials input pipeline.
- Implement a three-statement-informed DCF framework with explicit assumptions.
- Calculate trading comparables and precedent transaction multiples.
- Present valuation ranges, sensitivities and key transaction considerations.
- Produce concise, decision-useful outputs suitable for an investment committee discussion.

## Planned methodology
1. Define the target company, reporting currency, fiscal periods and source hierarchy.
2. Collect and document historical financials and market data.
3. Normalise financials and identify non-recurring items.
4. Forecast revenue, margins, taxes, working capital, capex and free cash flow.
5. Calculate enterprise and equity value using DCF, trading comps and precedents.
6. Run WACC, terminal growth, multiple and operating-case sensitivities.
7. Reconcile valuation methods and document limitations.

## Repository layout
- `data/`: raw, processed and source-register locations. Do not commit licensed or confidential data.
- `notebooks/`: exploratory and analytical notebooks.
- `src/`: reusable Python modules.
- `models/`: valuation model specifications and templates.
- `outputs/`: generated charts and reports.
- `docs/`: methodology, assumptions and decision log.
- `tests/`: unit and validation tests.

## Getting started
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Data and integrity
Record source, retrieval date, units, currency, period and any transformations for every input. Respect vendor licences and copyright. Use public, permitted data and clearly label estimates. Never present illustrative assumptions as reported facts.

## Disclaimer
Educational and portfolio research only; not investment, legal, tax or accounting advice.
