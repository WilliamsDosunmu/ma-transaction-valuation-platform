"""Integrated, simplified three-statement forecast for the target company.

All monetary values are USD millions. Operating working capital is forecast as a
percentage of incremental revenue. The balance sheet uses an opening reported
snapshot and an aggregated 'other net assets' line to avoid inventing unavailable
account-level forecasts. Stock-based compensation is added back to cash flow and
credited to equity; it remains an economic dilution cost outside this standalone
cash forecast.
"""
import pandas as pd


def build_three_statement_forecast(assumptions, opening_bs, base_revenue,
                                   revenue_growth, ebit_margin):
    """Build five linked income statement, cash flow and balance sheet periods."""
    if base_revenue <= 0:
        raise ValueError("Base revenue must be positive.")
    if len(revenue_growth) != len(ebit_margin) or not revenue_growth:
        raise ValueError("Revenue growth and EBIT margin arrays must be non-empty and equal length.")

    def v(key):
        return float(opening_bs[key])

    opening_operating_assets = (
        v("accounts_receivable") + v("deferred_commission_current")
        + v("prepaid_and_other_current_assets")
    )
    opening_operating_liabilities = (
        v("accounts_payable") + v("accrued_compensation")
        + v("accrued_commissions") + v("accrued_expenses")
        + v("deferred_revenue_current")
    )
    nwc = opening_operating_assets - opening_operating_liabilities
    cash = v("cash")
    investments = v("short_term_investments") + v("long_term_investments")
    net_depreciable_assets = v("net_depreciable_assets")
    debt = v("debt")
    equity = v("total_equity")
    other_net_assets = debt + equity - cash - investments - nwc - net_depreciable_assets

    tax_rate = float(assumptions["tax_rate"])
    da_pct = float(assumptions["da_pct_revenue"])
    capex_pct = float(assumptions["capex_pct_revenue"])
    nwc_pct = float(assumptions["nwc_pct_incremental_revenue"])
    sbc_pct = float(assumptions["stock_comp_pct_revenue"])
    debt_rate = float(assumptions["debt_interest_rate"])
    rows = []
    prior_revenue = float(base_revenue)

    for i, (growth, margin) in enumerate(zip(revenue_growth, ebit_margin), start=1):
        revenue = prior_revenue * (1 + float(growth))
        da = revenue * da_pct
        ebit = revenue * float(margin)
        ebitda = ebit + da
        capex = revenue * capex_pct
        delta_nwc = (revenue - prior_revenue) * nwc_pct
        stock_comp = revenue * sbc_pct
        interest = debt * debt_rate
        ebt = ebit - interest
        tax = max(ebt, 0.0) * tax_rate
        net_income = ebt - tax

        cfo = net_income + da + stock_comp - delta_nwc
        cfi = -capex
        cff = 0.0
        change_cash = cfo + cfi + cff
        ending_cash = cash + change_cash
        ending_nwc = nwc + delta_nwc
        ending_fixed_assets = net_depreciable_assets + capex - da
        ending_equity = equity + net_income + stock_comp

        assets = ending_cash + investments + ending_nwc + ending_fixed_assets + other_net_assets
        liabilities_and_equity = debt + ending_equity
        balance_check = assets - liabilities_and_equity

        rows.append({
            "year": f"Year {i}", "revenue": revenue, "revenue_growth": float(growth),
            "ebit_margin": float(margin), "ebit": ebit, "da": da, "ebitda": ebitda,
            "interest_expense": interest, "income_before_tax": ebt,
            "tax_expense": tax, "net_income": net_income,
            "stock_based_compensation": stock_comp, "change_in_nwc": delta_nwc,
            "cash_flow_from_operations": cfo, "capital_expenditure": capex,
            "cash_flow_from_investing": cfi, "cash_flow_from_financing": cff,
            "change_in_cash": change_cash, "ending_cash": ending_cash,
            "ending_investments": investments, "ending_nwc": ending_nwc,
            "ending_net_depreciable_assets": ending_fixed_assets,
            "ending_debt": debt, "ending_equity": ending_equity,
            "other_net_assets": other_net_assets, "total_assets": assets,
            "liabilities_and_equity": liabilities_and_equity,
            "balance_sheet_check": balance_check,
            "unlevered_free_cash_flow": ebit * (1 - tax_rate) + da - capex - delta_nwc,
        })
        prior_revenue, cash, nwc, net_depreciable_assets, equity = (
            revenue, ending_cash, ending_nwc, ending_fixed_assets, ending_equity
        )
    result = pd.DataFrame(rows)
    if not result.empty and result["balance_sheet_check"].abs().max() > 1e-6:
        raise ValueError("Three-statement forecast does not balance.")
    return result


def build_opening_balance_sheet(raw):
    """Convert the metric/value source register into a clean opening balance sheet dict."""
    if "metric" not in raw.columns or "value_usd_m" not in raw.columns:
        raise ValueError("Opening balance sheet file must contain metric and value_usd_m.")
    return dict(zip(raw["metric"], raw["value_usd_m"].astype(float)))
