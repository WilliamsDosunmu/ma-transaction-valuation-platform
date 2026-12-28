# M&A valuation methodology

## Data and LTM bridge
HubSpot annual financials are FY2023–FY2025 and Salesforce annual financials FY2024–FY2026. HubSpot nine-month FY2025 and FY2026 figures are stored separately. LTM to 30 September 2026 is calculated as FY2025 + 9M FY2026 - 9M FY2025. The opening target balance sheet is the reported 30 September 2026 Form 10-Q snapshot. Source URLs and classifications are recorded in the CSV data files and source register.

## DCF
UFCF = EBIT - cash taxes + D&A - capital expenditure - change in net working capital. Forecast drivers are editable in config/assumptions.json. Terminal value uses Gordon Growth: final forecast FCFF × (1 + g) / (WACC - g). WACC must exceed terminal growth. Equity value = enterprise value - debt + cash + short-term and long-term investments.

## WACC
Cost of equity = risk-free rate + beta × equity risk premium. WACC = equity weight × cost of equity + debt weight × pre-tax cost of debt × (1 - tax rate). The dashboard WACC is an explicit override; the CAPM calculation is a cross-check. Inputs are illustrative.

## Public trading comparables
The selected front-office software peer set uses fully diluted EV / CY2027E revenue multiples from Qatalyst Partners' selected-company analysis in the Braze merger proxy. Share prices and consensus estimates are dated 19 October 2026. HubSpot is shown in the source set but excluded from the selected peer median. The valuation range applies the 25th and 75th percentile peer multiples to the target's first forecast-year revenue. These are forward revenue multiples, not EV/EBITDA multiples.

## Precedent transactions
The precedent file records announced transaction value, value basis and last reported reference-year revenue. Only the Slack and Tableau deals, for which the cited company announcement explicitly states enterprise value, are included in the EV/revenue range. Reference-year revenue is not necessarily announcement-date LTM. Marketo's cash consideration proxy and Informatica's equity value are retained as transaction references but excluded from the EV range.

## Three-statement forecast
The five-year target forecast links the income statement, cash flow statement and balance sheet. It starts from the reported 30 September 2026 balance sheet. Net working capital is defined as accounts receivable, current deferred commissions and prepaid/other current assets less accounts payable, accrued compensation, accrued commissions, accrued expenses and current deferred revenue. Change in NWC is forecast as a percentage of incremental revenue. Stock compensation is added back to cash flow and credited to equity. Other net assets and net depreciable operating assets are aggregated to keep the forecast balanced without inventing granular account forecasts.

## Purchase price allocation
The PPA starts from scenario equity consideration and reported target book equity. Assumed fair-value step-ups are allocated to customer relationships, developed technology, trade name and property/equipment. A deferred tax liability is recognised on taxable fair-value step-ups because no tax basis step-up is assumed. Goodwill is the residual. Finite-lived assets are amortised straight-line over assumed useful lives. All fair values and useful lives are scenario assumptions.

## Transaction mechanics
Offer price = scenario unaffected share price × (1 + premium). Equity purchase price = offer price × diluted target shares. Offer EV = equity purchase price + target debt - cash - short-term investments - long-term investments. Cash, debt and stock funding percentages must total 100%. The simplified Year 1 EPS bridge includes LTM target earnings, year-one realised synergies, integration costs, after-tax debt interest and PPA amortisation.

## Limitations
This is not a full institutional merger model. It does not separately forecast lease liabilities, deferred revenue cohorts, deferred commissions, stock-based compensation dilution, share repurchases, foreign exchange, detailed tax attributes, transaction financing fees or a fully combined acquirer/target balance sheet. EPS accretion alone does not prove value creation. See docs/three_statement_and_ppa.md for detailed assumptions.
