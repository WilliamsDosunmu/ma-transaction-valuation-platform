# M&A valuation methodology

## Data
HubSpot annual financials are FY2023–FY2025 and Salesforce annual financials FY2024–FY2026. HubSpot nine-month FY2026 interim data are stored separately and not annualised. Fiscal year ends differ. Sources and classifications are recorded in data/source_register.csv.

## DCF
UFCF = EBIT − cash taxes + D&A − capital expenditure − change in net working capital. Forecast drivers are editable in config/assumptions.json. Terminal value uses Gordon Growth: final forecast FCFF × (1 + g) / (WACC − g). WACC must exceed terminal growth. Equity value = enterprise value − debt + cash + specified marketable securities.

## WACC
Cost of equity = risk-free rate + beta × equity risk premium. WACC = equity weight × cost of equity + debt weight × pre-tax cost of debt × (1 − tax rate). The dashboard WACC is an explicit override; the CAPM calculation is a cross-check. Inputs are illustrative.

## Multiples
Trading and precedent EV/EBITDA ranges are analyst scenario assumptions, not sourced market observations. A live case requires a peer set, date-stamped market capitalisation, debt, cash, LTM/NTM metrics and verified precedent deal terms.

## Transaction mechanics
Offer price = scenario unaffected share price × (1 + premium). Equity purchase price = offer price × diluted target shares. Offer EV = equity purchase price + target net debt. Cash, debt and stock funding percentages must total 100%. The simplified EPS bridge includes target earnings, after-tax synergies, integration costs, debt interest and new acquirer shares for stock consideration.

## Limitations
Not a full three-statement or merger model. Purchase accounting, goodwill/intangible amortisation, financing fees, tax attributes, full pro forma balance sheet, regulatory probability-weighting and live peer/precedent databases remain future extensions. EPS accretion alone does not prove value creation.
