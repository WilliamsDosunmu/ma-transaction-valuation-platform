"""Discounted cash flow valuation utilities."""
import pandas as pd

def project_fcff(last_revenue, revenue_growth, ebitda_margin, da_pct, capex_pct, nwc_pct_incremental_revenue, tax_rate):
    if len(revenue_growth)!=len(ebitda_margin) or not revenue_growth: raise ValueError("Forecasts must be non-empty and equal length.")
    rows=[]; prev=float(last_revenue)
    for year,(growth,margin) in enumerate(zip(revenue_growth,ebitda_margin),1):
        revenue=prev*(1+growth); ebitda=revenue*margin; da=revenue*da_pct; ebit=ebitda-da
        taxes=max(ebit,0)*tax_rate; capex=revenue*capex_pct; nwc=(revenue-prev)*nwc_pct_incremental_revenue
        fcff=ebit-taxes+da-capex-nwc
        rows.append({"year":year,"revenue":revenue,"ebitda":ebitda,"da":da,"ebit":ebit,"cash_taxes":taxes,"capex":capex,"change_nwc":nwc,"fcff":fcff})
        prev=revenue
    return pd.DataFrame(rows)

def dcf_valuation(fcff,wacc,terminal_growth):
    if not fcff or wacc<=terminal_growth or wacc<=0: raise ValueError("WACC must be positive and exceed terminal growth.")
    if any(x<0 for x in fcff): raise ValueError("FCFF forecasts must be non-negative in this simplified model.")
    pv=sum(cf/(1+wacc)**(i+1) for i,cf in enumerate(fcff))
    tv=fcff[-1]*(1+terminal_growth)/(wacc-terminal_growth); pvtv=tv/(1+wacc)**len(fcff)
    return {"pv_explicit_fcff":pv,"terminal_value":tv,"pv_terminal_value":pvtv,"enterprise_value":pv+pvtv,"terminal_value_pct_ev":pvtv/(pv+pvtv)}
