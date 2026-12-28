"""Generate downloadable Excel, PDF and PowerPoint advisory materials."""
from io import BytesIO
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from pptx import Presentation
from pptx.util import Inches,Pt
def excel_bytes(m):
    out=BytesIO()
    with pd.ExcelWriter(out,engine="openpyxl") as w:
        m["target_history"].to_excel(w,sheet_name="Target History",index=False); m["acquirer_history"].to_excel(w,sheet_name="Acquirer History",index=False); m["forecast"].to_excel(w,sheet_name="DCF Forecast",index=False)
        pd.DataFrame([{"WACC":m["wacc"],"Terminal Growth":m["terminal_growth"],"DCF EV":m["dcf"]["enterprise_value"],"DCF Equity Value":m["dcf_equity_value"],"Value Per Share":m["dcf_per_share"],"Offer Price":m["offer_price"],"Premium":m["premium"],"Purchase Equity Value":m["purchase_equity_value"],"Offer EV":m["offer_enterprise_value"],"EPS Impact %":m["accretion"]["accretion_dilution_pct"]}]).to_excel(w,sheet_name="Deal Summary",index=False)
        pd.DataFrame([m["wacc_build"]]).to_excel(w,sheet_name="WACC Build",index=False)
    out.seek(0); return out.getvalue()
def pdf_bytes(m):
    out=BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4); styles=getSampleStyleSheet()
    story=[Paragraph("M&amp;A Transaction &amp; Valuation Platform",styles["Title"]),Paragraph("Hypothetical Salesforce acquisition of HubSpot",styles["Heading2"]),Spacer(1,12),Paragraph("Educational simulation. Historical financials are sourced from public filings; forecasts, share price, premium, multiples, funding and synergies are illustrative. No actual offer or advisory mandate is implied.",styles["BodyText"]),Spacer(1,14)]
    rows=[["Metric","Illustrative output"],["DCF enterprise value",f"USD {m['dcf']['enterprise_value']:,.1f}m"],["DCF equity value",f"USD {m['dcf_equity_value']:,.1f}m"],["DCF value per share",f"USD {m['dcf_per_share']:,.2f}"],["Offer price",f"USD {m['offer_price']:,.2f}"],["Offer premium",f"{m['premium']:.1%}"],["Purchase equity value",f"USD {m['purchase_equity_value']:,.1f}m"],["Offer enterprise value",f"USD {m['offer_enterprise_value']:,.1f}m"],["WACC / terminal growth",f"{m['wacc']:.2%} / {m['terminal_growth']:.2%}"],["EPS impact",f"{m['accretion']['accretion_dilution_pct']:+.1f}%"]]
    t=Table(rows,colWidths=[240,220]); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F3A5F")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),7)])); story += [t,Spacer(1,16),Paragraph("Diligence priorities",styles["Heading2"]),Paragraph("Validate customer overlap, churn, product integration, technology and cyber security, quality of earnings, deferred revenue, capitalised software, working capital, talent retention, regulatory exposure and synergy delivery. A positive EPS bridge alone does not establish value creation.",styles["BodyText"])]
    doc.build(story); out.seek(0); return out.getvalue()
def pptx_bytes(m):
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    def add(title,bullets):
        s=prs.slides.add_slide(prs.slide_layouts[1]); s.shapes.title.text=title; tf=s.placeholders[1].text_frame; tf.clear()
        for i,b in enumerate(bullets):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=b; p.font.size=Pt(22)
    s=prs.slides.add_slide(prs.slide_layouts[0]); s.shapes.title.text="Hypothetical Salesforce / HubSpot"; s.placeholders[1].text="M&A transaction assessment | Illustrative investment committee case"
    add("Strategic rationale",["CRM, marketing, sales and service software adjacency","Potential cross-selling and enterprise customer expansion","Diligence required on churn, roadmap, talent and regulatory risk"])
    add("Valuation summary",[f"DCF enterprise value: USD {m['dcf']['enterprise_value']:,.0f}m",f"DCF equity value: USD {m['dcf_equity_value']:,.0f}m",f"DCF value per share: USD {m['dcf_per_share']:,.2f}",f"Scenario offer price: USD {m['offer_price']:,.2f}"])
    add("Transaction economics",[f"Purchase equity value: USD {m['purchase_equity_value']:,.0f}m",f"Offer enterprise value: USD {m['offer_enterprise_value']:,.0f}m",f"Illustrative EPS impact: {m['accretion']['accretion_dilution_pct']:+.1f}%"])
    add("Diligence and caveats",["Validate peer group, precedent multiples and financing","Stress-test WACC, terminal growth and synergy timing","EPS accretion does not prove value creation","All transaction terms and forecasts are illustrative"])
    out=BytesIO(); prs.save(out); out.seek(0); return out.getvalue()
