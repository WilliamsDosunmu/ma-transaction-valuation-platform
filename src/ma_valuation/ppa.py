"""Purchase price allocation and identifiable intangible amortisation schedule."""
import pandas as pd


def purchase_price_allocation(consideration, book_equity, assumptions, tax_rate):
    """Estimate acquisition-date identifiable net assets and goodwill.

    Assumes no tax basis step-up: taxable fair-value step-ups create a deferred tax
    liability. This is an illustrative allocation, not a valuation of identifiable
    intangible assets or an accounting conclusion.
    """
    if consideration <= 0 or book_equity < 0 or not 0 < tax_rate < 1:
        raise ValueError("Invalid PPA inputs.")
    items = [
        ("Customer relationships", float(assumptions["ppa_customer_relationships_m"]),
         float(assumptions["ppa_customer_relationships_life_years"])),
        ("Developed technology", float(assumptions["ppa_developed_technology_m"]),
         float(assumptions["ppa_developed_technology_life_years"])),
        ("Trade name", float(assumptions["ppa_trade_name_m"]),
         float(assumptions["ppa_trade_name_life_years"])),
        ("Property and equipment", float(assumptions["ppa_ppe_step_up_m"]),
         float(assumptions["ppa_ppe_life_years"])),
    ]
    if any(value < 0 or life <= 0 for _, value, life in items):
        raise ValueError("PPA fair-value step-ups must be non-negative and useful lives positive.")
    step_up = sum(value for _, value, _ in items)
    dtl = step_up * tax_rate
    fair_value_net_assets = book_equity + step_up - dtl
    goodwill = consideration - fair_value_net_assets
    if goodwill < 0:
        raise ValueError("The illustrative PPA produces a bargain purchase; review assumptions.")

    rows = [
        {"item": "Book value of target equity", "amount_usd_m": book_equity, "classification": "Reported opening balance sheet"},
    ]
    for name, value, life in items:
        rows.append({"item": f"{name} fair-value step-up", "amount_usd_m": value,
                     "classification": f"Illustrative; {life:g}-year useful life"})
    rows.extend([
        {"item": "Deferred tax liability on step-ups", "amount_usd_m": -dtl,
         "classification": "Illustrative; assumes no tax basis step-up"},
        {"item": "Fair value of identifiable net assets", "amount_usd_m": fair_value_net_assets,
         "classification": "Calculated"},
        {"item": "Equity purchase consideration", "amount_usd_m": consideration,
         "classification": "Scenario offer price x diluted shares"},
        {"item": "Goodwill", "amount_usd_m": goodwill, "classification": "Residual"},
    ])
    schedule = []
    for year in range(1, 6):
        amort = sum(value / life for _, value, life in items if year <= life)
        schedule.append({
            "year": f"Year {year}", "ppa_amortisation": amort,
            "dtl_reversal_tax_benefit": amort * tax_rate,
            "after_tax_earnings_charge": amort * (1 - tax_rate),
        })
    return {
        "allocation": pd.DataFrame(rows),
        "amortisation_schedule": pd.DataFrame(schedule),
        "total_step_up": step_up, "deferred_tax_liability": dtl,
        "fair_value_net_assets": fair_value_net_assets, "goodwill": goodwill,
        "annual_amortisation": schedule[0]["ppa_amortisation"],
    }
