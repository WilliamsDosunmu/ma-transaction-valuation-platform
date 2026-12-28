"""Interactive M&A valuation and advisory dashboard."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"src"))
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ma_valuation.model import run_model,load_case
from ma_valuation.dcf import dcf_valuation
from ma_valuation.reports import excel_bytes,pdf_bytes,pptx_bytes
st.set_page_config(page_title="M&A Valuation Platform",page_icon="📊",layout="wide")
st.title("M&A Transaction & Valuation Platform")
st.caption("Hypothetical Salesforce acquisition of HubSpot | USD millions unless stated otherwise")
st.warning("Educational simulation. Historical financials are based on company filings; forecasts, offer price, premium, multiples, funding and synergies are illustrative. Not an actual offer or investment recommendation.")
base,financials,interim=load_case()
with st.sidebar:
    st.header("Valuation assumptions")
    wacc=st.slider("WACC",.07,.17,float(base["wacc_override"]),.0025,format="%.2%%")
    tg=st.slider("Terminal growth",.005,.04,float(base["terminal_growth"]),.0025,format="%.2%%")
    premium=st.slider("Offer premium",0.,.60,float(base["offer_premium"]),.01,format="%.0%%")
    price=st.number_input("Unaffected target share price (scenario USD)",min_value=1.0,value=float(base["target_share_price"]),step=5.0)
    synergy=st.number_input("Full synergy run-rate (USDm)",min_value=0.0,value=float(base["synergy_run_rate_m"]),step=25.0)
    cash_pct=st.slider("Cash funding",0.,1.,float(base["cash_funding_pct"]),.05)
    stock_pct=st.slider("Stock funding",0.,1-cash_pct,float(base["stock_funding_pct"]),.05)
    debt_pct=1-cash_pct-stock_pct
    st.caption(f"Debt funding: {debt_pct:.0%}")
m=run_model(wacc,tg,premium,{"target_share_price":price,"synergy_run_rate_m":synergy,"cash_funding_pct":cash_pct,"debt_funding_pct":debt_pct,"stock_funding_pct":stock_pct})
a=m["assumptions"]; ac=m["accretion"]
k=st.columns(5)
k[0].metric("DCF enterprise value",f"USD {m['dcf']['enterprise_value']:,.0f}m"); k[1].metric("DCF equity value",f"USD {m['dcf_equity_value']:,.0f}m"); k[2].metric("DCF value / share",f"USD {m['dcf_per_share']:,.2f}"); k[3].metric("Scenario offer price",f"USD {m['offer_price']:,.2f}"); k[4].metric("EPS impact",f"{ac['accretion_dilution_pct']:+.1f}%")
tabs=st.tabs(["Executive summary","Historical financials","DCF & WACC","Valuation football field","Merger consequences","Client materials"])
with tabs[0]:
    st.subheader("Transaction thesis")
    st.write("Potential strategic fit across CRM, marketing automation, sales enablement and customer service. Potential levers include cross-selling, enterprise customer expansion and product integration.")
    st.write("Key risks: product overlap, customer churn, channel conflict, integration complexity, talent retention, cyber security and regulatory scrutiny.")
    st.dataframe(m["target_history"][["fiscal_year","revenue","operating_income","da","ebitda","operating_cash_flow"]],use_container_width=True,hide_index=True)
    st.caption("HubSpot FY2023–FY2025 reported annual financials.")
with tabs[1]:
    company=st.selectbox("Company",["HubSpot","Salesforce"]); h=financials[financials.company==company]
    st.dataframe(h,use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(h,x="fiscal_year",y="revenue",markers=True,title=f"{company} revenue (reported, USDm)"),use_container_width=True)
    st.subheader("Latest HubSpot interim snapshot"); st.dataframe(interim,use_container_width=True,hide_index=True)
    st.caption("Nine months ended 30 September 2026; not annualised.")
with tabs[2]:
    st.write(f"PV explicit FCFF: USD {m['dcf']['pv_explicit_fcff']:,.1f}m | PV terminal value: USD {m['dcf']['pv_terminal_value']:,.1f}m | Terminal value share: {m['dcf']['terminal_value_pct_ev']:.1%}")
    st.dataframe(m["forecast"].style.format("{:,.1f}"),use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(m["forecast"],x="year",y=["revenue","fcff"],markers=True,title="Forecast revenue and FCFF"),use_container_width=True)
    wb=m["wacc_build"]; st.write(f"CAPM cost of equity: {wb['cost_of_equity']:.2%}; after-tax cost of debt: {wb['after_tax_cost_of_debt']:.2%}; applied WACC override: {wacc:.2%}.")
    sens=[]
    for rate in [max(.03,wacc-.02),wacc,wacc+.02]:
        for growth in [max(.001,tg-.01),tg,tg+.01]:
            if rate>growth: sens.append({"WACC":rate,"Terminal growth":growth,"EV":dcf_valuation(m["forecast"].fcff.tolist(),rate,growth)["enterprise_value"]})
    st.dataframe(pd.DataFrame(sens).pivot(index="WACC",columns="Terminal growth",values="EV").style.format("USD {:,.0f}"),use_container_width=True)
with tabs[3]:
    tr=m["trading_range"]; pr=m["precedent_range"]; ev=m["dcf"]["enterprise_value"]
    field=pd.DataFrame([{"method":"DCF","low":ev*.9,"high":ev*1.1},{"method":"Trading comparables","low":tr[0],"high":tr[1]},{"method":"Precedent transactions","low":pr[0],"high":pr[1]}])
    fig=go.Figure()
    for _,r in field.iterrows(): fig.add_trace(go.Scatter(x=[r.low,r.high],y=[r.method,r.method],mode="lines+markers",line={"width":12},name=r.method))
    fig.update_layout(title="Enterprise value football field (illustrative)",xaxis_title="Enterprise value (USDm)",showlegend=False)
    st.plotly_chart(fig,use_container_width=True); st.dataframe(field,use_container_width=True,hide_index=True)
    st.caption("EV/EBITDA ranges are analyst scenario assumptions, not sourced market observations or verified transaction precedents.")
with tabs[4]:
    st.write(f"Target net debt/(cash): USD {m['net_debt']:,.1f}m. Negative indicates net cash.")
    st.write(f"Equity purchase price: USD {m['purchase_equity_value']:,.1f}m | Offer EV: USD {m['offer_enterprise_value']:,.1f}m.")
    c=st.columns(3); c[0].metric("Standalone EPS",f"USD {ac['standalone_eps']:.2f}"); c[1].metric("Pro forma EPS",f"USD {ac['pro_forma_eps']:.2f}"); c[2].metric("EPS accretion / dilution",f"{ac['accretion_dilution_pct']:+.1f}%")
    st.write(f"Debt funding USD {ac['debt_funding']:,.1f}m | Stock funding USD {ac['stock_funding']:,.1f}m | New shares {ac['new_shares_m']:,.2f}m.")
    st.caption("Simplified EPS bridge; excludes purchase accounting, detailed tax attributes, fees and full pro forma balance sheet.")
with tabs[5]:
    st.subheader("Download advisory materials")
    st.download_button("Download Excel valuation workbook",excel_bytes(m),"ma_valuation_model.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("Download PDF advisory report",pdf_bytes(m),"ma_advisory_report.pdf","application/pdf")
    st.download_button("Download PowerPoint pitchbook",pptx_bytes(m),"ma_pitchbook.pptx","application/vnd.openxmlformats-officedocument.presentationml.presentation")
