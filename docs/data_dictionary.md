# Data dictionary

All reported historical financial amounts are USD millions unless stated otherwise. Source URLs and classification are recorded in data/source_register.csv.

## company_financials.csv
- company: HubSpot or Salesforce.
- fiscal_year: company fiscal-year label (fiscal year ends differ).
- revenue, operating_income, da, ebitda: reported values or EBITDA calculated as operating income plus D&A.
- capex: purchases of property/equipment plus capitalised software development where disclosed.
- operating_cash_flow: reported cash flow from operations.
- cash, marketable_securities, total_debt: balance-sheet values when available; blank means not included/verified, not zero.

## interim_financials.csv
HubSpot nine months ended 30 September 2026. Interim figures are not annualised. Shares are millions. Cash and short-term investments are latest reported balances.

## assumptions.json
The transaction share price, premium, forecast operating drivers, WACC override, CAPM parameters, multiples, funding structure and synergy assumptions are illustrative. Target cash, short-term investments, debt and shares are anchored to the 30 September 2026 interim filing where specified. Replace scenario assumptions with documented, date-stamped inputs for a real case.
