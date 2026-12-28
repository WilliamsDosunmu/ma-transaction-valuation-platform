"""Load reported data and run the integrated M&A valuation and accounting case."""
import json
from pathlib import Path
import pandas as pd
from .dcf import project_fcff, dcf_valuation, equity_value_from_ev
from .transaction import offer_price, purchase_equity_value, accretion_dilution
from .wacc import calculate_wacc
from .three_statement import build_three_statement_forecast, build_opening_balance_sheet
from .ppa import purchase_price_allocation
from .merger_model import build_merger_schedule
from .pro_forma import build_combined_pro_forma

ROOT = Path(__file__).resolve().parents[2]


def load_case():
    assumptions = json.loads((ROOT / "config/assumptions.json").read_text())
    financials = pd.read_csv(ROOT / "data/company_financials.csv")
    interim = pd.read_csv(ROOT / "data/interim_financials.csv")
    comps = pd.read_csv(ROOT / "data/comparable_companies.csv")
    precedents = pd.read_csv(ROOT / "data/precedent_transactions.csv")
    opening_raw = pd.read_csv(ROOT / "data/opening_balance_sheet.csv")
    acquirer_opening_raw = pd.read_csv(ROOT / "data/acquirer_opening_balance_sheet.csv")
    return assumptions, financials, interim, comps, precedents, opening_raw, acquirer_opening_raw


def _ltm_target_metrics(financials, interim):
    annual = financials[(financials.company == "HubSpot") & (financials.fiscal_year == "FY2025")]
    current = interim[interim.period.str.startswith("9M FY2026")]
    prior = interim[interim.period.str.startswith("9M FY2025")]
    if annual.empty or current.empty or prior.empty:
        raise ValueError("FY2025 and both nine-month interim periods are required to calculate LTM metrics.")
    a, c, p = annual.iloc[-1], current.iloc[-1], prior.iloc[-1]
    metrics = {}
    for metric in ["revenue", "operating_income", "da", "ebitda", "operating_cash_flow"]:
        metrics[metric] = float(a[metric]) + float(c[metric]) - float(p[metric])
    metrics["net_income"] = float(a["net_income"]) + float(c["net_income"]) - float(p["net_income"])
    metrics["period"] = "LTM to 2026-09-30"
    return metrics


def run_model(wacc=None, terminal_growth=None, premium=None, overrides=None):
    base, financials, interim, comps, precedents, opening_raw, acquirer_opening_raw = load_case()
    a = {**base, **(overrides or {})}
    target = financials[financials.company == "HubSpot"].sort_values("fiscal_year")
    acquirer = financials[financials.company == "Salesforce"].sort_values("fiscal_year")
    if target.empty or acquirer.empty:
        raise ValueError("Missing company history.")

    opening_bs = build_opening_balance_sheet(opening_raw)
    ltm = _ltm_target_metrics(financials, interim)
    wacc_build = calculate_wacc(
        a["risk_free_rate"], a["equity_risk_premium"], a["beta"],
        a["pre_tax_cost_of_debt"], a["tax_rate"], a["target_debt_weight"]
    )
    applied_wacc = float(a["wacc_override"] if wacc is None else wacc)
    tg = float(a["terminal_growth"] if terminal_growth is None else terminal_growth)
    prem = float(a["offer_premium"] if premium is None else premium)

    forecast = project_fcff(
        ltm["revenue"], a["revenue_growth"], a["ebit_margin"],
        a["da_pct_revenue"], a["capex_pct_revenue"],
        a["nwc_pct_incremental_revenue"], a["tax_rate"]
    )
    dcf = dcf_valuation(forecast.fcff.tolist(), applied_wacc, tg)
    equity_value = equity_value_from_ev(
        dcf["enterprise_value"], a["target_debt_m"], a["target_cash_m"],
        a["target_marketable_securities_m"] + a["target_long_term_investments_m"]
    )

    offer = offer_price(a["target_share_price"], prem)
    purchase = purchase_equity_value(offer, a["target_shares_m"])
    net_debt = a["target_debt_m"] - a["target_cash_m"] - a["target_marketable_securities_m"] - a["target_long_term_investments_m"]
    offer_ev = purchase + net_debt

    peer_comps = comps[comps.ticker != "HUBS"].copy()
    peer_multiples = peer_comps["ev_to_cy27e_revenue"].astype(float)
    peer_low, peer_high = peer_multiples.quantile(0.25), peer_multiples.quantile(0.75)
    cy27_revenue = float(forecast.iloc[0]["revenue"])
    trading_range = (cy27_revenue * peer_low, cy27_revenue * peer_high)
    peer_median = float(peer_multiples.median())

    ev_precedents = precedents[precedents.include_in_ev_range.astype(str).str.lower().isin(["true", "1", "yes"])].copy()
    ev_precedents["value_to_revenue"] = ev_precedents["value_to_revenue"].astype(float)
    if ev_precedents.empty:
        raise ValueError("At least one precedent with an explicitly reported enterprise value is required.")
    precedent_low_multiple = float(ev_precedents.value_to_revenue.min())
    precedent_high_multiple = float(ev_precedents.value_to_revenue.max())
    precedent_range = (cy27_revenue * precedent_low_multiple, cy27_revenue * precedent_high_multiple)

    three_statement = build_three_statement_forecast(
        a, opening_bs, ltm["revenue"], a["revenue_growth"], a["ebit_margin"]
    )
    ppa = purchase_price_allocation(
        purchase, opening_bs["total_equity"], a, a["tax_rate"]
    )
    accretion = accretion_dilution(
        a["acquirer_net_income_m"], a["acquirer_diluted_shares_m"],
        ltm["net_income"], purchase, a["cash_funding_pct"], a["debt_funding_pct"],
        a["stock_funding_pct"], a["acquirer_share_price"], a["debt_interest_rate"],
        a["tax_rate"], a["synergy_run_rate_m"] * a["synergy_realisation_year_1"],
        a["integration_cost_m"], ppa["annual_amortisation"]
    )
    merger = build_merger_schedule(a, purchase, ltm["net_income"], ppa["annual_amortisation"])
    # Use the detailed Year 1 bridge (including foregone cash interest and average debt)
    # as the headline EPS output.
    year1 = merger["schedule"].iloc[0]
    accretion.update({
        "standalone_eps": float(year1["standalone_eps"]),
        "pro_forma_eps": float(year1["pro_forma_eps"]),
        "eps_change": float(year1["pro_forma_eps"] - year1["standalone_eps"]),
        "accretion_dilution_pct": float(year1["eps_accretion_dilution_pct"]),
        "debt_funding": merger["debt_funding"],
        "stock_funding": merger["stock_funding"],
        "new_shares_m": merger["new_shares_m"],
        "after_tax_interest": float(year1["after_tax_interest"]),
        "cash_interest_foregone": merger["cash_interest_foregone"],
    })
    combined_pro_forma = build_combined_pro_forma(acquirer_opening_raw, opening_raw, ppa, merger)
    return {
        "assumptions": a, "target_history": target, "acquirer_history": acquirer,
        "interim": interim, "ltm_metrics": ltm, "opening_balance_sheet": opening_raw,
        "forecast": forecast, "three_statement": three_statement, "dcf": dcf,
        "dcf_equity_value": equity_value, "dcf_per_share": equity_value / a["target_shares_m"],
        "net_debt": net_debt, "trading_range": trading_range,
        "peer_comps": peer_comps, "peer_median": peer_median,
        "precedent_transactions": precedents, "ev_precedents": ev_precedents,
        "precedent_range": precedent_range, "precedent_multiples": (precedent_low_multiple, precedent_high_multiple),
        "offer_price": offer, "purchase_equity_value": purchase,
        "offer_enterprise_value": offer_ev, "premium": prem,
        "wacc": applied_wacc, "wacc_build": wacc_build,
        "terminal_growth": tg, "accretion": accretion, "ppa": ppa, "merger": merger,
        "acquirer_opening_balance_sheet": acquirer_opening_raw, "combined_pro_forma": combined_pro_forma,
    }
