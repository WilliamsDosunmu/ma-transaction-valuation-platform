"""Build a sourced acquisition-date pro forma balance sheet from both companies.

Salesforce balance sheet: 31 October 2026. HubSpot balance sheet: 30 September
2026 (latest available in this case dataset). The one-month date mismatch is
explicitly disclosed and must be refreshed to a common close date in live deals.
All values are USD millions.
"""
import pandas as pd


def build_combined_pro_forma(acquirer_raw, target_raw, ppa, merger):
    def read(raw):
        if not {"metric", "value_usd_m", "period"}.issubset(raw.columns):
            raise ValueError("Balance sheet source file must contain metric, value_usd_m and period.")
        return dict(zip(raw["metric"], raw["value_usd_m"].astype(float)))

    acq, tgt = read(acquirer_raw), read(target_raw)

    def get(d, key):
        if key not in d:
            raise ValueError(f"Missing sourced balance sheet metric: {key}")
        return float(d[key])

    target_known_assets = sum(get(tgt, k) for k in [
        "cash", "short_term_investments", "long_term_investments",
        "accounts_receivable", "deferred_commission_current",
        "prepaid_and_other_current_assets", "net_depreciable_assets"
    ])
    target_known_liabilities = sum(get(tgt, k) for k in [
        "accounts_payable", "accrued_compensation", "accrued_commissions",
        "accrued_expenses", "deferred_revenue_current", "debt"
    ])
    target_other_assets = get(tgt, "total_assets") - target_known_assets
    target_other_liabilities = get(tgt, "total_liabilities") - target_known_liabilities
    if target_other_assets < -1e-6 or target_other_liabilities < -1e-6:
        raise ValueError("Target residual asset/liability reconciliation is negative; review source mapping.")

    cash_payment = float(merger["cash_funding"])
    fees = float(merger["transaction_fees"])
    debt_raised = float(merger["debt_funding"])
    stock_issued = float(merger["stock_funding"])
    if cash_payment + debt_raised + stock_issued != merger["total_uses"] - fees:
        if abs(cash_payment + debt_raised + stock_issued - (merger["total_uses"] - fees)) > 1e-6:
            raise ValueError("Funding sources do not equal purchase consideration.")

    customer = float(ppa["allocation"].loc[ppa["allocation"]["item"] == "Customer relationships fair-value step-up", "amount_usd_m"].iloc[0])
    technology = float(ppa["allocation"].loc[ppa["allocation"]["item"] == "Developed technology fair-value step-up", "amount_usd_m"].iloc[0])
    trade_name = float(ppa["allocation"].loc[ppa["allocation"]["item"] == "Trade name fair-value step-up", "amount_usd_m"].iloc[0])
    ppe_step = float(ppa["allocation"].loc[ppa["allocation"]["item"] == "Property and equipment fair-value step-up", "amount_usd_m"].iloc[0])
    dtl = float(ppa["deferred_tax_liability"])
    goodwill = float(ppa["goodwill"])

    assets = [
        ("Cash and cash equivalents", get(acq, "cash") + get(tgt, "cash") - cash_payment - fees),
        ("Marketable securities", get(acq, "marketable_securities") + get(tgt, "short_term_investments")),
        ("Accounts receivable", get(acq, "accounts_receivable") + get(tgt, "accounts_receivable")),
        ("Capitalised contract costs", get(acq, "capitalised_contract_costs_current") + get(acq, "capitalised_contract_costs_noncurrent")),
        ("Prepaid, deferred commission and other current assets", get(acq, "prepaid_and_other_current_assets") + get(tgt, "prepaid_and_other_current_assets") + get(tgt, "deferred_commission_current")),
        ("Property, equipment and capitalised software", get(acq, "property_and_equipment") + get(tgt, "net_depreciable_assets") + ppe_step),
        ("Operating lease right-of-use assets", get(acq, "operating_lease_rou_assets")),
        ("Strategic and long-term investments", get(acq, "strategic_investments") + get(tgt, "long_term_investments")),
        ("Goodwill", get(acq, "goodwill") + goodwill),
        ("Acquired intangible assets", get(acq, "acquired_intangible_assets") + customer + technology + trade_name),
        ("Other target assets and acquirer deferred tax/other assets", target_other_assets + get(acq, "deferred_tax_and_other_assets")),
    ]
    liabilities = [
        ("Accounts payable and accrued liabilities", get(acq, "accounts_payable_accrued_and_other_current_liabilities") + sum(get(tgt, k) for k in ["accounts_payable", "accrued_compensation", "accrued_commissions", "accrued_expenses"])),
        ("Current operating lease liabilities", get(acq, "operating_lease_liabilities_current")),
        ("Unearned/deferred revenue", get(acq, "unearned_revenue") + get(tgt, "deferred_revenue_current")),
        ("Current debt", get(acq, "debt_current")),
        ("Noncurrent debt including acquisition financing", get(acq, "debt_noncurrent") + debt_raised),
        ("Noncurrent operating lease liabilities", get(acq, "operating_lease_liabilities_noncurrent")),
        ("Other noncurrent liabilities and target residual liabilities", get(acq, "other_noncurrent_liabilities") + target_other_liabilities),
        ("Deferred tax liability from PPA", dtl),
    ]
    target_book_equity = get(tgt, "total_equity")
    equity = [
        ("Salesforce existing stockholders' equity", get(acq, "total_equity")),
        ("HubSpot historical stockholders' equity before elimination", target_book_equity),
        ("Elimination of HubSpot historical stockholders' equity", -target_book_equity),
        ("New acquirer shares issued as consideration", stock_issued),
        ("Transaction fees expensed at close", -fees),
    ]
    total_assets = sum(v for _, v in assets)
    total_liabilities = sum(v for _, v in liabilities)
    total_equity = sum(v for _, v in equity)
    check = total_assets - total_liabilities - total_equity
    if abs(check) > 1e-5:
        raise ValueError(f"Combined pro forma balance sheet does not balance: {check:.6f} USDm.")

    rows = []
    for section, entries in [("Assets", assets), ("Liabilities", liabilities), ("Equity", equity)]:
        rows.extend({"section": section, "line_item": name, "value_usd_m": value} for name, value in entries)
    rows.extend([
        {"section": "Control", "line_item": "Total assets", "value_usd_m": total_assets},
        {"section": "Control", "line_item": "Total liabilities", "value_usd_m": total_liabilities},
        {"section": "Control", "line_item": "Total equity", "value_usd_m": total_equity},
        {"section": "Control", "line_item": "Total liabilities and equity", "value_usd_m": total_liabilities + total_equity},
        {"section": "Control", "line_item": "Balance sheet check", "value_usd_m": check},
    ])
    return {
        "balance_sheet": pd.DataFrame(rows),
        "total_assets": total_assets, "total_liabilities": total_liabilities,
        "total_equity": total_equity, "balance_sheet_check": check,
        "acquirer_period": str(acquirer_raw["period"].iloc[0]),
        "target_period": str(target_raw["period"].iloc[0]),
        "target_residual_assets": target_other_assets,
        "target_residual_liabilities": target_other_liabilities,
    }
