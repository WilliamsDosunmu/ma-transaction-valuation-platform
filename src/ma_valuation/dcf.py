"""Operating forecast and DCF valuation."""
import pandas as pd
def project_fcff(last_revenue,revenue_growth,ebit_margin,da_pct,capex_pct,nwc_pct_incremental_revenue,tax_rate):
    if len(revenue_growth)!=len(ebit_margin) or not revenue_growth: raise ValueError("Growth and margin forecasts must match.")
    if last_revenue<=0 or not 0<=tax_rate<1 or any(g<=-1 for g in revenue_growth): raise ValueError("Invalid forecast assumptions.")
    rows=[]; prev=float(last_revenue)
    for year,(growth,margin) in enumerate(zip(revenue_growth,ebit_margin),1):
        rev=prev*(1+growth); ebit=rev*margin; da=rev*da_pct; capex=rev*capex_pct
        nwc=(rev-prev)*nwc_pct_incremental_revenue; taxes=max(ebit,0)*tax_rate
        fcff=ebit-taxes+da-capex-nwc
        rows.append({"year":year,"revenue":rev,"growth":growth,"ebit_margin":margin,"ebit":ebit,"da":da,"capex":capex,"change_nwc":nwc,"cash_taxes":taxes,"fcff":fcff}); prev=rev
    return pd.DataFrame(rows)
def dcf_valuation(fcff,wacc,terminal_growth):
    if not fcff or wacc<=terminal_growth or wacc<=0: raise ValueError("WACC must be positive and exceed terminal growth.")
    pv=sum(cf/(1+wacc)**(i+1) for i,cf in enumerate(fcff)); tv=fcff[-1]*(1+terminal_growth)/(wacc-terminal_growth); pvtv=tv/(1+wacc)**len(fcff); ev=pv+pvtv
    return {"pv_explicit_fcff":pv,"terminal_value":tv,"pv_terminal_value":pvtv,"enterprise_value":ev,"terminal_value_pct_ev":pvtv/ev if ev else 0}
def equity_value_from_ev(ev,debt,cash,securities=0,other_claims=0):
    return ev-debt+cash+securities-other_claims
