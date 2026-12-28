"""Interactive M&A valuation, trading comparables, three-statement and PPA dashboard."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ma_valuation.model import run_model, load_case
from ma_valuation.dcf import dcf_valuation
from ma_valuation.reports import excel_bytes, pdf_bytes, pptx_bytes

st.set_page_config(page_title="M&A Valuation Platform", page_icon="📊", layout="wide")
st.title("M&A Transaction & Valuation Platform")
st.caption("Hypothetical Salesforce acquisition of HubSpot | USD millions unless stated otherwise")
st.warning("Educational simulation. Historical financials and selected deal terms are sourced from public filings or company announcements. Forecasts, transaction assumptions and PPA allocations are illustrative. Not an actual offer or investment recommendation.")

base, financials, interim, comps, precedents, opening_bs, acquirer_opening_bs = load_case()
with st.sidebar:
    st.header("Valuation assumptions")
    wacc = st.slider("WACC", .07, .17, float(base["wacc_override"]), .0025, format="%.2%%")
    tg = st.slider("Terminal growth", .005, .04, float(base["terminal_growth"]), .0025, format="%.2%%")
    premium = st.slider("Offer premium", 0., .60, float(base["offer_premium"]), .01, format="%.0%%")
    price = st.number_input("Unaffected target share price (scenario USD)", min_value=1.0, value=float(base["target_share_price"]), step=5.0)
    synergy = st.number_input("Full synergy run-rate (USDm)", min_value=0.0, value=float(base["synergy_run_rate_m"]), step=25.0)
    cash_pct = st.slider("Cash funding", 0., 1., float(base["cash_funding_pct"]), .05)
    stock_pct = st.slider("Stock funding", 0., 1-cash_pct, min(float(base["stock_funding_pct"]), 1-cash_pct), .05)
    debt_pct = 1-cash_pct-stock_pct
    st.caption(f"Debt funding: {debt_pct:.0%}")
    st.subheader("Illustrative PPA assumptions")
    customer_step = st.number_input("Customer relationships step-up (USDm)", min_value=0.0, value=float(base["ppa_customer_relationships_m"]), step=50.0)
    technology_step = st.number_input("Developed technology step-up (USDm)", min_value=0.0, value=float(base["ppa_developed_technology_m"]), step=50.0)
    trade_name_step = st.number_input("Trade name step-up (USDm)", min_value=0.0, value=float(base["ppa_trade_name_m"]), step=25.0)
overrides = {
    "target_share_price": price, "synergy_run_rate_m": synergy,
    "cash_funding_pct": cash_pct, "debt_funding_pct": debt_pct,
    "stock_funding_pct": stock_pct, "ppa_customer_relationships_m": customer_step,
    "ppa_developed_technology_m": technology_step, "ppa_trade_name_m": trade_name_step,
}
m = run_model(wacc, tg, premium, overrides)
a, ac = m["assumptions"], m["accretion"]
k = st.columns(5)
k[0].metric("DCF enterprise value", f"USD {m['dcf']['enterprise_value']:,.0f}m")
k[1].metric("DCF equity value", f"USD {m['dcf_equity_value']:,.0f}m")
k[2].metric("DCF value / share", f"USD {m['dcf_per_share']:,.2f}")
k[3].metric("Scenario offer price", f"USD {m['offer_price']:,.2f}")
k[4].metric("Year 1 EPS impact", f"{ac['accretion_dilution_pct']:+.1f}%")

tabs = st.tabs(["Executive summary", "Historical financials", "DCF & WACC", "Valuation football field", "Public comps & precedents", "Three statements & PPA", "Merger consequences", "Combined pro forma", "Client materials"])
with tabs[0]:
    st.subheader("Transaction thesis")
    st.write("Potential strategic fit across CRM, marketing automation, sales enablement and customer service. Potential levers include cross-selling, enterprise customer expansion and product integration.")
    st.write("Key risks: product overlap, customer churn, channel conflict, integration complexity, talent retention, cyber security and regulatory scrutiny.")
    st.dataframe(m["target_history"][["fiscal_year", "revenue", "operating_income", "da", "ebitda", "operating_cash_flow"]], use_container_width=True, hide_index=True)
    st.caption("HubSpot FY2023–FY2025 reported annual financials.")
    st.write(f"LTM revenue to 30 September 2026: USD {m['ltm_metrics']['revenue']:,.1f}m; LTM EBITDA: USD {m['ltm_metrics']['ebitda']:,.1f}m.")
    st.write(f"Scenario offer enterprise value: USD {m['offer_enterprise_value']:,.1f}m. Net cash is deducted from equity consideration to bridge to enterprise value.")
with tabs[1]:
    company = st.selectbox("Company", ["HubSpot", "Salesforce"])
    h = financials[financials.company == company]
    st.dataframe(h, use_container_width=True, hide_index=True)
    st.plotly_chart(px.line(h, x="fiscal_year", y="revenue", markers=True, title=f"{company} revenue (reported, USDm)"), use_container_width=True)
    st.subheader("HubSpot interim results")
    st.dataframe(interim, use_container_width=True, hide_index=True)
    st.caption("Nine-month figures are reported and not annualised. LTM is calculated as FY2025 plus 9M FY2026 less 9M FY2025.")
    st.subheader("Opening balance sheet")
    st.dataframe(opening_bs, use_container_width=True, hide_index=True)
with tabs[2]:
    st.write(f"PV explicit FCFF: USD {m['dcf']['pv_explicit_fcff']:,.1f}m | PV terminal value: USD {m['dcf']['pv_terminal_value']:,.1f}m | Terminal value share: {m['dcf']['terminal_value_pct_ev']:.1%}")
    st.dataframe(m["forecast"].style.format("{:,.1f}"), use_container_width=True, hide_index=True)
    st.plotly_chart(px.line(m["forecast"], x="year", y=["revenue", "fcff"], markers=True, title="Forecast revenue and unlevered FCF"), use_container_width=True)
    wb = m["wacc_build"]
    st.write(f"CAPM cost of equity: {wb['cost_of_equity']:.2%}; after-tax cost of debt: {wb['after_tax_cost_of_debt']:.2%}; applied WACC: {wacc:.2%}.")
    sens = []
    for rate in [max(.03, wacc-.02), wacc, wacc+.02]:
        for growth in [max(.001, tg-.01), tg, tg+.01]:
            if rate > growth:
                sens.append({"WACC": rate, "Terminal growth": growth, "EV": dcf_valuation(m["forecast"].fcff.tolist(), rate, growth)["enterprise_value"]})
    st.dataframe(pd.DataFrame(sens).pivot(index="WACC", columns="Terminal growth", values="EV").style.format("USD {:,.0f}"), use_container_width=True)
with tabs[3]:
    field = pd.DataFrame([
        {"method": "DCF", "low": m["dcf"]["enterprise_value"]*.9, "high": m["dcf"]["enterprise_value"]*1.1},
        {"method": "Public trading comps (EV/CY27E revenue)", "low": m["trading_range"][0], "high": m["trading_range"][1]},
        {"method": "Selected precedent EV/revenue", "low": m["precedent_range"][0], "high": m["precedent_range"][1]},
    ])
    fig = go.Figure()
    for _, r in field.iterrows():
        fig.add_trace(go.Scatter(x=[r.low, r.high], y=[r.method, r.method], mode="lines+markers", line={"width": 12}, name=r.method))
    fig.update_layout(title="Enterprise value football field", xaxis_title="Enterprise value (USDm)", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(field, use_container_width=True, hide_index=True)
    st.caption("Public comps use CY2027E EV/revenue multiples. Precedent range uses only transactions whose cited announcement explicitly reports enterprise value; only two selected transactions qualify, and reference-year revenue is not announcement-date LTM.")
with tabs[4]:
    st.subheader("Selected public trading comparables")
    st.dataframe(m["peer_comps"], use_container_width=True, hide_index=True)
    st.metric("Selected peer median EV / CY27E revenue", f"{m['peer_median']:.2f}x")
    st.caption("Source: Qatalyst Partners selected-company analysis in the Braze merger proxy; share prices and consensus estimates as of 19 October 2026. HubSpot is excluded from the peer median.")
    st.subheader("Precedent transactions")
    st.dataframe(m["precedent_transactions"], use_container_width=True, hide_index=True)
    st.caption("Only Tableau and Slack have explicitly reported EV in this selected set and are used in the precedent EV/revenue range. Marketo and Informatica remain visible as deal references but their cited headline values are cash consideration or equity value, not EV.")
with tabs[5]:
    st.subheader("Linked five-year three-statement forecast")
    st.dataframe(m["three_statement"].style.format("{:,.1f}"), use_container_width=True, hide_index=True)
    st.line_chart(m["three_statement"].set_index("year")[["revenue", "ebitda", "net_income", "ending_cash"]])
    max_check = m["three_statement"]["balance_sheet_check"].abs().max()
    st.success(f"Balance sheet check: maximum absolute difference USD {max_check:.6f}m")
    st.caption("Simplified linked statements using reported 30 September 2026 opening balances. 'Other net assets' and 'net depreciable assets' are aggregated; detailed lease, deferred revenue, commission and tax schedules are not modelled.")
    st.subheader("Purchase price allocation")
    ppa = m["ppa"]
    p1, p2, p3 = st.columns(3)
    p1.metric("Illustrative goodwill", f"USD {ppa['goodwill']:,.0f}m")
    p2.metric("Identifiable asset step-ups", f"USD {ppa['total_step_up']:,.0f}m")
    p3.metric("Annual PPA amortisation", f"USD {ppa['annual_amortisation']:,.0f}m")
    st.dataframe(ppa["allocation"], use_container_width=True, hide_index=True)
    st.subheader("PPA amortisation and deferred tax reversal")
    st.dataframe(ppa["amortisation_schedule"], use_container_width=True, hide_index=True)
    st.caption("All intangible fair values and useful lives are scenario assumptions, not independent valuation conclusions. Deferred tax assumes no corresponding tax basis step-up.")
with tabs[6]:
    st.write(f"Target LTM net income: USD {m['ltm_metrics']['net_income']:,.1f}m. Target net debt/(cash): USD {m['net_debt']:,.1f}m; negative indicates net cash.")
    st.write(f"Equity purchase consideration: USD {m['purchase_equity_value']:,.1f}m | Offer enterprise value: USD {m['offer_enterprise_value']:,.1f}m.")
    c = st.columns(3)
    c[0].metric("Standalone acquirer EPS", f"USD {ac['standalone_eps']:.2f}")
    c[1].metric("Pro forma EPS", f"USD {ac['pro_forma_eps']:.2f}")
    c[2].metric("Year 1 EPS accretion / dilution", f"{ac['accretion_dilution_pct']:+.1f}%")
    st.write(f"Debt funding USD {ac['debt_funding']:,.1f}m | Stock funding USD {ac['stock_funding']:,.1f}m | New shares {ac['new_shares_m']:,.2f}m.")
    st.write(f"After-tax debt interest USD {ac['after_tax_interest']:,.1f}m | Foregone after-tax cash interest USD {ac.get('cash_interest_foregone', 0):,.1f}m | Annual PPA amortisation USD {m['ppa']['annual_amortisation']:,.1f}m.")
    st.subheader("Transaction sources & uses")
    st.dataframe(m["merger"]["sources_uses"], use_container_width=True, hide_index=True)
    st.metric("Sources less uses", f"USD {m['merger']['sources_uses_check']:,.6f}m")
    st.subheader("Five-year merger financing and EPS bridge")
    st.dataframe(m["merger"]["schedule"], use_container_width=True, hide_index=True)
    st.caption("Includes cash-funded transaction fees, foregone after-tax cash interest, average-debt interest, scheduled debt amortisation, synergy ramp, integration costs, PPA amortisation and stock dilution. Funding percentages apply to equity consideration; transaction fees are funded separately with acquirer cash.")
    st.warning("A full combined-company pro forma balance sheet is not presented: the repository does not contain a verified acquirer balance sheet on a matching acquisition date. No acquirer assets or liabilities have been fabricated. The target standalone three-statement forecast and acquisition sources & uses are shown separately.")
with tabs[7]:
    pf = m["combined_pro_forma"]
    st.subheader("Combined-company pro forma balance sheet")
    st.caption(f"Illustrative close using latest available reported snapshots: Salesforce {pf['acquirer_period']} and HubSpot {pf['target_period']}. Dates differ by one month; this is explicitly a preliminary combined view, not a same-day closing balance sheet.")
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Pro forma total assets", f"USD {pf['total_assets']:,.0f}m")
    p2.metric("Pro forma total liabilities", f"USD {pf['total_liabilities']:,.0f}m")
    p3.metric("Pro forma equity", f"USD {pf['total_equity']:,.0f}m")
    p4.metric("Balance sheet check", f"USD {pf['balance_sheet_check']:,.6f}m")
    st.dataframe(pf["balance_sheet"], use_container_width=True, hide_index=True)
    st.subheader("Source balance sheet: Salesforce")
    st.dataframe(acquirer_opening_bs, use_container_width=True, hide_index=True)
    st.subheader("Acquisition accounting bridge")
    st.write(f"New acquisition debt: USD {m['merger']['debt_funding']:,.1f}m | Cash consideration funded: USD {m['merger']['cash_funding']:,.1f}m | New shares: USD {m['merger']['stock_funding']:,.1f}m.")
    st.write(f"New goodwill: USD {m['ppa']['goodwill']:,.1f}m | PPA deferred tax liability: USD {m['ppa']['deferred_tax_liability']:,.1f}m | Transaction fees expensed at close: USD {m['merger']['transaction_fees']:,.1f}m.")
    st.caption("Target residual assets and liabilities are calculated as reported totals less separately identified line items. Target historical equity is eliminated on consolidation. New goodwill and identifiable intangible step-ups follow the illustrative PPA. Transaction fees reduce cash and retained earnings. All PPA fair values are assumptions.")
with tabs[8]:
    st.subheader("Download client materials")
    st.download_button("Download Excel valuation workbook", excel_bytes(m), "ma_valuation_model.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("Download PDF advisory report", pdf_bytes(m), "ma_advisory_report.pdf", "application/pdf")
    st.download_button("Download PowerPoint pitchbook", pptx_bytes(m), "ma_pitchbook.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation")
