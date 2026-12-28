"""Load reported company data and run integrated M&A valuation."""
import json
from pathlib import Path
import pandas as pd
from .dcf import project_fcff,dcf_valuation,equity_value_from_ev
from .multiples import valuation_range
from .transaction import offer_price,purchase_equity_value,accretion_dilution
from .wacc import calculate_wacc
ROOT=Path(__file__).resolve().parents[2]
def load_case():
    return json.loads((ROOT/"config/assumptions.json").read_text()),pd.read_csv(ROOT/"data/company_financials.csv"),pd.read_csv(ROOT/"data/interim_financials.csv")
def run_model(wacc=None,terminal_growth=None,premium=None,overrides=None):
    base,financials,interim=load_case(); a={**base,**(overrides or {})}
    target=financials[financials.company=="HubSpot"].sort_values("fiscal_year"); acquirer=financials[financials.company=="Salesforce"].sort_values("fiscal_year")
    if target.empty or acquirer.empty: raise ValueError("Missing company history.")
    last=target.iloc[-1]
    wb=calculate_wacc(a["risk_free_rate"],a["equity_risk_premium"],a["beta"],a["pre_tax_cost_of_debt"],a["tax_rate"],a["target_debt_weight"])
    wacc=float(a["wacc_override"] if wacc is None else wacc); tg=float(a["terminal_growth"] if terminal_growth is None else terminal_growth); prem=float(a["offer_premium"] if premium is None else premium)
    forecast=project_fcff(float(last.revenue),a["revenue_growth"],a["ebit_margin"],a["da_pct_revenue"],a["capex_pct_revenue"],a["nwc_pct_incremental_revenue"],a["tax_rate"])
    dcf=dcf_valuation(forecast.fcff.tolist(),wacc,tg); net_debt=a["target_debt_m"]-a["target_cash_m"]-a["target_marketable_securities_m"]
    equity=equity_value_from_ev(dcf["enterprise_value"],a["target_debt_m"],a["target_cash_m"],a["target_marketable_securities_m"])
    price=offer_price(a["target_share_price"],prem); purchase=purchase_equity_value(price,a["target_shares_m"])
    tr=valuation_range(float(last.ebitda),a["trading_ev_ebitda_low"],a["trading_ev_ebitda_high"]); pr=valuation_range(float(last.ebitda),a["precedent_ev_ebitda_low"],a["precedent_ev_ebitda_high"])
    acc=accretion_dilution(a["acquirer_net_income_m"],a["acquirer_diluted_shares_m"],a["target_net_income_m"],purchase,a["cash_funding_pct"],a["debt_funding_pct"],a["stock_funding_pct"],a["acquirer_share_price"],a["debt_interest_rate"],a["tax_rate"],a["synergy_run_rate_m"]*a["synergy_realisation_year_1"],a["integration_cost_m"])
    return {"assumptions":a,"target_history":target,"acquirer_history":acquirer,"interim":interim,"forecast":forecast,"dcf":dcf,"dcf_equity_value":equity,"dcf_per_share":equity/a["target_shares_m"],"net_debt":net_debt,"trading_range":tr,"precedent_range":pr,"offer_price":price,"purchase_equity_value":purchase,"offer_enterprise_value":purchase+net_debt,"premium":prem,"wacc":wacc,"wacc_build":wb,"terminal_growth":tg,"accretion":acc}
