"""Interactive M&A valuation dashboard."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"src"))
import pandas as pd
from io import BytesIO
import plotly.express as px
import streamlit as st
from ma_valuation.model import run_model,load_case
st.set_page_config(page_title="M&A Valuation Platform",page_icon="📊",layout="wide")
st.title("M&A Transaction & Valuation Platform")
st.caption("Hypothetical Salesforce acquisition of HubSpot | USD millions unless stated otherwise")
st.warning("Synthetic educational assumptions only — not an actual offer, transaction, investment recommendation or client mandate.")
base,_=load_case()
with st.sidebar:
    st.header("Deal assumptions")
    wacc=st.slider("WACC",.06,.16,float(base["wacc"]),.005,format="%.1%%")
    tg=st.slider("Terminal growth",.005,.04,float(base["terminal_growth"]),.0025,format="%.2%%")
    premium=st.slider("Offer premium",0.,.60,float(base["offer_premium"]),.01,format="%.0%%")
m=run_model(wacc,tg,premium)
k=st.columns(4)
k[0].metric("Offer price / share",f"${m['offer_price']:,.2f}")
k[1].metric("Equity purchase price",f"${m['purchase_equity_value']:,.0f}m")
k[2].metric("DCF enterprise value",f"${m['dcf']['enterprise_value']:,.0f}m")
k[3].metric("EPS impact",f"{m['accretion']['accretion_dilution_pct']:+.1f}%")
t1,t2,t3,t4=st.tabs(["Executive summary","DCF valuation","Trading & precedent comps","Deal analysis"])
with t1:
    st.subheader("Strategic rationale")
    st.write("Illustrative product adjacency, cross-selling, enterprise customer expansion and potential operating efficiencies.")
    st.write(f"Offer premium: **{premium:.0%}** | Offer enterprise value: **${m['offer_enterprise_value']:,.0f}m**.")
    st.write("Diligence priorities: customer overlap and churn, product integration, sales execution, talent retention, regulatory review and synergy delivery.")
    st.dataframe(pd.DataFrame({"Method":["DCF","Trading comps","Precedent transactions"],"Low EV":[m["dcf"]["enterprise_value"],m["comps_range"][0],m["precedent_range"][0]],"High EV":[m["dcf"]["enterprise_value"],m["comps_range"][1],m["precedent_range"][1]]}),use_container_width=True,hide_index=True)
with t2:
    st.write(f"PV explicit FCFF: ${m['dcf']['pv_explicit_fcff']:,.1f}m | PV terminal value: ${m['dcf']['pv_terminal_value']:,.1f}m")
    st.write(f"Terminal value share of EV: {m['dcf']['terminal_value_pct_ev']:.1%}")
    st.dataframe(m["forecast"].style.format("{:,.1f}"),use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(m["forecast"],x="year",y="fcff",markers=True,title="Forecast unlevered free cash flow"),use_container_width=True)
    from ma_valuation.dcf import dcf_valuation
    sens=[]
    for rate in [wacc-.01,wacc,wacc+.01]:
        for growth in [max(.001,tg-.005),tg,tg+.005]:
            if rate>growth: sens.append({"WACC":rate,"Terminal growth":growth,"EV":dcf_valuation(m["forecast"].fcff.tolist(),rate,growth)["enterprise_value"]})
    st.dataframe(pd.DataFrame(sens).pivot(index="WACC",columns="Terminal growth",values="EV").style.format("${:,.0f}"),use_container_width=True)
with t3:
    st.caption("Illustrative multiples only: 18–26x trading comparables and 20–30x precedents. Not sourced market observations.")
    st.dataframe(pd.DataFrame({"Method":["Trading comps","Precedent transactions"],"Low EV":[m["comps_range"][0],m["precedent_range"][0]],"High EV":[m["comps_range"][1],m["precedent_range"][1]]}).style.format("${:,.0f}m"),use_container_width=True,hide_index=True)
with t4:
    st.write(f"Funding mix: {base['cash_funding_pct']:.0%} cash / {1-base['cash_funding_pct']:.0%} debt.")
    st.metric("Standalone acquirer EPS",f"${m['accretion']['standalone_eps']:.2f}")
    st.metric("Illustrative pro forma EPS",f"${m['accretion']['pro_forma_eps']:.2f}",f"{m['accretion']['accretion_dilution_pct']:+.1f}%")
    st.caption("Simplified annualised EPS bridge; excludes purchase accounting, stock consideration, fees and other complexities.")
st.divider()
st.download_button("Download forecast CSV",m["forecast"].to_csv(index=False),"ma_forecast.csv","text/csv")
excel = BytesIO()
with pd.ExcelWriter(excel, engine="openpyxl") as writer:
    m["history"].to_excel(writer, sheet_name="Historical Inputs", index=False)
    m["forecast"].to_excel(writer, sheet_name="DCF Forecast", index=False)
    pd.DataFrame([{"WACC":m["wacc"],"Terminal Growth":m["terminal_growth"],"DCF EV":m["dcf"]["enterprise_value"],"Offer Price":m["offer_price"],"Equity Purchase Price":m["purchase_equity_value"],"Offer EV":m["offer_enterprise_value"],"EPS Impact %":m["accretion"]["accretion_dilution_pct"]}]).to_excel(writer, sheet_name="Deal Summary", index=False)
st.download_button("Download Excel valuation workbook",excel.getvalue(),"ma_valuation_model.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
