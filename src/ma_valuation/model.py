"""Load case inputs and run the full illustrative valuation."""
import json
from pathlib import Path
import pandas as pd
from .dcf import project_fcff,dcf_valuation
from .multiples import valuation_range
from .transaction import offer_price,purchase_equity_value,accretion_dilution
ROOT=Path(__file__).resolve().parents[2]
def load_case():
    return json.loads((ROOT/"config/assumptions.json").read_text()),pd.read_csv(ROOT/"data/illustrative_financials.csv")
def run_model(wacc=None,terminal_growth=None,premium=None):
    a,data=load_case(); hist=data[data.company=="HubSpot"].sort_values("year")
    if len(hist)<2: raise ValueError("At least two target history periods required.")
    last=hist.iloc[-1]
    forecast=project_fcff(last.revenue,[.22,.19,.16,.13,.10],[.13,.16,.19,.21,.22],.018,.045,.12,a["tax_rate"])
    wacc=a["wacc"] if wacc is None else float(wacc); tg=a["terminal_growth"] if terminal_growth is None else float(terminal_growth); prem=a["offer_premium"] if premium is None else float(premium)
    dcf=dcf_valuation(forecast.fcff.tolist(),wacc,tg)
    comp=valuation_range(float(last.ebitda),18,26); prec=valuation_range(float(last.ebitda),20,30)
    price=offer_price(a["target_current_share_price"],prem); equity=purchase_equity_value(price,a["target_shares_m"])
    acc=accretion_dilution(a["acquirer_net_income_m"],a["acquirer_shares_m"],120,equity,a["cash_funding_pct"],a["debt_interest_rate"],a["tax_rate"],a["synergy_run_rate_m"]*a["synergy_realisation_year_1"],a["integration_cost_m"])
    return {"assumptions":a,"history":hist,"forecast":forecast,"dcf":dcf,"comps_range":comp,"precedent_range":prec,"offer_price":price,"purchase_equity_value":equity,"offer_enterprise_value":equity+a["target_net_debt_m"],"premium":prem,"wacc":wacc,"terminal_growth":tg,"accretion":acc}
