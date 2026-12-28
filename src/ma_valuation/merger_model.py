"""Transaction sources & uses, debt amortisation and multi-year EPS bridge.

All monetary values are USD millions. This is an illustrative acquisition model,
not a full combined-company balance sheet or accounting opinion.
"""
import pandas as pd


def build_merger_schedule(assumptions, purchase_equity_value, target_net_income,
                         ppa_annual_amortisation):
    """Build balanced sources/uses and a five-year acquisition EPS bridge."""
    a = assumptions
    cash_pct = float(a["cash_funding_pct"])
    debt_pct = float(a["debt_funding_pct"])
    stock_pct = float(a["stock_funding_pct"])
    if min(cash_pct, debt_pct, stock_pct) < 0 or abs(cash_pct + debt_pct + stock_pct - 1) > 1e-8:
        raise ValueError("Cash, debt and stock funding percentages must be non-negative and total 100%.")
    if purchase_equity_value <= 0 or a["acquirer_share_price"] <= 0:
        raise ValueError("Purchase consideration and acquirer share price must be positive.")

    fees = float(a.get("transaction_fees_m", 0.0))
    if fees < 0:
        raise ValueError("Transaction fees cannot be negative.")
    cash_funding = purchase_equity_value * cash_pct
    debt_funding = purchase_equity_value * debt_pct
    stock_funding = purchase_equity_value * stock_pct
    uses = purchase_equity_value + fees
    sources = cash_funding + debt_funding + stock_funding + fees
    sources_uses = pd.DataFrame([
        {"item": "Equity purchase consideration", "uses_usd_m": purchase_equity_value, "sources_usd_m": 0.0},
        {"item": "Transaction fees (cash-funded)", "uses_usd_m": fees, "sources_usd_m": 0.0},
        {"item": "Acquirer cash contribution", "uses_usd_m": 0.0, "sources_usd_m": cash_funding + fees},
        {"item": "New acquisition debt", "uses_usd_m": 0.0, "sources_usd_m": debt_funding},
        {"item": "Acquirer stock issued", "uses_usd_m": 0.0, "sources_usd_m": stock_funding},
    ])
    # Cash funding percentages apply to purchase consideration; fees are an
    # additional cash use and are funded with additional acquirer cash.
    opening_debt = debt_funding
    amort_pct = float(a.get("debt_annual_amortisation_pct", 0.05))
    debt_rate = float(a["debt_interest_rate"])
    tax_rate = float(a["tax_rate"])
    cash_yield = float(a.get("cash_interest_yield", 0.04))
    if not 0 <= amort_pct <= 1 or debt_rate < 0 or cash_yield < 0:
        raise ValueError("Invalid debt amortisation or interest assumptions.")

    ramp = a.get("synergy_realisation_by_year", [0.35, 0.65, 0.85, 1.0, 1.0])
    integration = a.get("integration_cost_by_year_m", [450.0, 250.0, 100.0, 0.0, 0.0])
    if len(ramp) != 5 or len(integration) != 5:
        raise ValueError("Synergy ramp and integration cost schedules must each contain five years.")

    acq_income = float(a["acquirer_net_income_m"])
    acq_shares = float(a["acquirer_diluted_shares_m"])
    new_shares = stock_funding / float(a["acquirer_share_price"])
    cash_interest_foregone = (cash_funding + fees) * cash_yield * (1 - tax_rate)
    debt = opening_debt
    rows = []
    for year in range(1, 6):
        repayment = min(debt, opening_debt * amort_pct)
        average_debt = debt - repayment / 2
        interest = average_debt * debt_rate
        after_tax_interest = interest * (1 - tax_rate)
        synergy = float(a["synergy_run_rate_m"]) * float(ramp[year - 1])
        integration_cost = float(integration[year - 1])
        transaction_fee_expense = fees if year == 1 else 0.0
        ppa_amort = float(ppa_annual_amortisation)
        incremental_earnings = (
            float(target_net_income)
            + (synergy - integration_cost - ppa_amort - transaction_fee_expense) * (1 - tax_rate)
            - after_tax_interest - cash_interest_foregone
        )
        standalone_eps = acq_income / acq_shares
        pro_forma_eps = (acq_income + incremental_earnings) / (acq_shares + new_shares)
        rows.append({
            "year": f"Year {year}", "opening_debt": debt, "debt_repayment": repayment,
            "closing_debt": debt - repayment, "average_debt": average_debt,
            "cash_interest_foregone": cash_interest_foregone,
            "interest_expense": interest, "after_tax_interest": after_tax_interest,
            "synergies": synergy, "integration_costs": integration_cost,
            "transaction_fee_expense": transaction_fee_expense,
            "ppa_amortisation": ppa_amort, "target_net_income": target_net_income,
            "incremental_earnings": incremental_earnings,
            "standalone_eps": standalone_eps, "pro_forma_eps": pro_forma_eps,
            "eps_accretion_dilution_pct": (pro_forma_eps / standalone_eps - 1) * 100,
        })
        debt -= repayment

    if abs(sources - uses) > 1e-6:
        raise ValueError("Transaction sources and uses do not balance.")
    return {
        "sources_uses": sources_uses, "schedule": pd.DataFrame(rows),
        "cash_funding": cash_funding, "debt_funding": debt_funding,
        "stock_funding": stock_funding, "new_shares_m": new_shares,
        "transaction_fees": fees, "total_uses": uses,
        "total_sources": sources, "sources_uses_check": sources - uses,
        "cash_interest_foregone": cash_interest_foregone,
    }
