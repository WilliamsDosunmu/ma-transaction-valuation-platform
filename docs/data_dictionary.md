# Data dictionary

All reported historical financial amounts are USD millions unless stated otherwise. Source URLs and classification are recorded in data/source_register.csv and the relevant data CSVs.

## company_financials.csv
- company: HubSpot or Salesforce.
- fiscal_year: company fiscal-year label (fiscal year ends differ).
- revenue, operating_income, da, ebitda, net_income: reported annual values; EBITDA is operating income plus D&A.
- capex: purchases of property/equipment plus capitalised software development where disclosed.
- operating_cash_flow: reported cash flow from operations.
- cash, marketable_securities, total_debt: balance-sheet values when available; blank means not included/verified, not zero.

## interim_financials.csv
HubSpot nine-month FY2025 and FY2026 results ended 30 September. Interim figures are not annualised. LTM is calculated as FY2025 plus 9M FY2026 less 9M FY2025. Shares are millions. Cash and short-term investments are latest reported balances.

## opening_balance_sheet.csv
Reported HubSpot balance sheet data as of 30 September 2026, in USD millions. Operating current assets and liabilities are used to derive net working capital. Net depreciable assets aggregates property/equipment, capitalised software and intangible assets.

## comparable_companies.csv
Selected front-office software companies and CY2027E EV/revenue multiples from Qatalyst Partners' analysis in the Braze merger proxy. Market price and analyst estimate date: 19 October 2026. HubSpot is included as a reference row but excluded from the selected peer median.

## precedent_transactions.csv
Selected acquisition announcements, headline transaction value, value basis, reference-year revenue and value/revenue. Only rows flagged include_in_ev_range are used in the precedent EV/revenue valuation range. Revenue periods are not necessarily announcement-date LTM.

## assumptions.json
The transaction share price, premium, forecast operating drivers, WACC override, CAPM parameters, funding structure, synergies, integration costs and PPA values/useful lives are illustrative. Target cash, investments, debt and shares are anchored to the 30 September 2026 interim filing where specified. Replace scenario assumptions with documented, date-stamped inputs for a real case.
