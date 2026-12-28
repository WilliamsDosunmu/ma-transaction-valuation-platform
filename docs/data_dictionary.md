# Data dictionary
All included data are synthetic teaching inputs, in USD millions unless noted.

- company: company identifier used by the example.
- year: illustrative fiscal year.
- revenue: revenue.
- ebitda: earnings before interest, tax, depreciation and amortisation.
- da: depreciation and amortisation.
- ebit: earnings before interest and tax.
- capex: capital expenditure.
- change_nwc: change in net working capital.
- tax_rate: assumed tax rate.

See config/assumptions.json for transaction inputs, units and definitions. Forecast growth and margin assumptions are explicitly visible in src/ma_valuation/model.py. Replace all synthetic values with source-documented figures before using the platform for real-world analysis.
