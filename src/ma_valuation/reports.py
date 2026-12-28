"""Generate Excel, PDF and PowerPoint client materials for the M&A case."""
from io import BytesIO
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from pptx import Presentation
from pptx.util import Inches, Pt


def excel_bytes(m):
    out = BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        m["target_history"].to_excel(w, sheet_name="Target History", index=False)
        m["acquirer_history"].to_excel(w, sheet_name="Acquirer History", index=False)
        m["interim"].to_excel(w, sheet_name="Interim Data", index=False)
        m["forecast"].to_excel(w, sheet_name="DCF Forecast", index=False)
        m["three_statement"].to_excel(w, sheet_name="Three Statement", index=False)
        m["peer_comps"].to_excel(w, sheet_name="Trading Comps", index=False)
        m["precedent_transactions"].to_excel(w, sheet_name="Precedents", index=False)
        m["ppa"]["allocation"].to_excel(w, sheet_name="PPA Allocation", index=False)
        m["ppa"]["amortisation_schedule"].to_excel(w, sheet_name="PPA Amortisation", index=False)
        m["merger"]["sources_uses"].to_excel(w, sheet_name="Sources & Uses", index=False)
        m["merger"]["schedule"].to_excel(w, sheet_name="Merger EPS Schedule", index=False)
        m["combined_pro_forma"]["balance_sheet"].to_excel(w, sheet_name="Combined Pro Forma BS", index=False)
        m["acquirer_opening_balance_sheet"].to_excel(w, sheet_name="Acquirer Opening BS", index=False)
        m["opening_balance_sheet"].to_excel(w, sheet_name="Opening Balance Sheet", index=False)
        pd.DataFrame([{
            "LTM Revenue": m["ltm_metrics"]["revenue"],
            "LTM EBITDA": m["ltm_metrics"]["ebitda"],
            "WACC": m["wacc"], "Terminal Growth": m["terminal_growth"],
            "DCF EV": m["dcf"]["enterprise_value"], "DCF Equity Value": m["dcf_equity_value"],
            "Value Per Share": m["dcf_per_share"], "Offer Price": m["offer_price"],
            "Premium": m["premium"], "Purchase Equity Value": m["purchase_equity_value"],
            "Offer EV": m["offer_enterprise_value"], "Peer Median EV/CY27E Revenue": m["peer_median"],
            "Goodwill": m["ppa"]["goodwill"], "Annual PPA Amortisation": m["ppa"]["annual_amortisation"],
            "Year 1 EPS Impact %": m["accretion"]["accretion_dilution_pct"],
            "Transaction Fees": m["merger"]["transaction_fees"],
            "Sources / Uses Check": m["merger"]["sources_uses_check"],
            "Combined PF Total Assets": m["combined_pro_forma"]["total_assets"],
            "Combined PF Total Liabilities": m["combined_pro_forma"]["total_liabilities"],
            "Combined PF Total Equity": m["combined_pro_forma"]["total_equity"],
            "Combined PF Balance Check": m["combined_pro_forma"]["balance_sheet_check"],
        }]).to_excel(w, sheet_name="Deal Summary", index=False)
        pd.DataFrame([m["wacc_build"]]).to_excel(w, sheet_name="WACC Build", index=False)
    out.seek(0)
    return out.getvalue()


def pdf_bytes(m):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("M&amp;A Transaction &amp; Valuation Platform", styles["Title"]),
        Paragraph("Hypothetical Salesforce acquisition of HubSpot", styles["Heading2"]),
        Spacer(1, 12),
        Paragraph("Educational simulation. Historical financials and selected transaction terms are sourced from public filings or company announcements. Forecasts, offer terms, multiples, funding, synergies and PPA fair values are illustrative.", styles["BodyText"]),
        Spacer(1, 14),
    ]
    rows = [
        ["Metric", "Illustrative output"],
        ["LTM revenue to 30 Sep 2026", f"USD {m['ltm_metrics']['revenue']:,.1f}m"],
        ["LTM EBITDA", f"USD {m['ltm_metrics']['ebitda']:,.1f}m"],
        ["DCF enterprise value", f"USD {m['dcf']['enterprise_value']:,.1f}m"],
        ["DCF equity value", f"USD {m['dcf_equity_value']:,.1f}m"],
        ["DCF value per share", f"USD {m['dcf_per_share']:,.2f}"],
        ["Scenario offer price", f"USD {m['offer_price']:,.2f}"],
        ["Offer enterprise value", f"USD {m['offer_enterprise_value']:,.1f}m"],
        ["Public peer median EV / CY27E revenue", f"{m['peer_median']:.2f}x"],
        ["Illustrative goodwill", f"USD {m['ppa']['goodwill']:,.1f}m"],
        ["Combined pro forma total assets", f"USD {m['combined_pro_forma']['total_assets']:,.1f}m"],
        ["Combined pro forma balance check", f"USD {m['combined_pro_forma']['balance_sheet_check']:,.6f}m"],
        ["Annual PPA amortisation", f"USD {m['ppa']['annual_amortisation']:,.1f}m"],
        ["WACC / terminal growth", f"{m['wacc']:.2%} / {m['terminal_growth']:.2%}"],
        ["Year 1 EPS impact", f"{m['accretion']['accretion_dilution_pct']:+.1f}%"],
    ]
    table = Table(rows, colWidths=[245, 215])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), .4, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [table, Spacer(1, 14), Paragraph("Model integrity", styles["Heading2"]),
              Paragraph(f"The five-year target balance sheet balances in every forecast period; maximum absolute check is USD {m['three_statement']['balance_sheet_check'].abs().max():.6f}m. The model uses an aggregated other-net-assets line and simplified operating working capital.", styles["BodyText"]),
              Spacer(1, 10), Paragraph("Diligence priorities", styles["Heading2"]),
              Paragraph("Validate customer overlap, churn, product integration, technology and cyber security, quality of earnings, deferred revenue, capitalised software, working capital, talent retention, regulatory exposure, purchase price allocation and synergy delivery. EPS accretion alone does not establish value creation.", styles["BodyText"]),
              Spacer(1, 10), Paragraph("Caveats", styles["Heading2"]),
              Paragraph("The public comparable analysis uses forward CY2027E EV/revenue multiples as of 19 October 2026. The precedent range uses two selected reported-EV transactions with lagged fiscal-year revenue denominators; other deal references are excluded where the cited value is equity value or cash consideration. PPA values and useful lives are assumptions requiring independent valuation. This is not a fairness opinion, investment, legal, tax or accounting advice.", styles["BodyText"])]
    doc.build(story)
    out.seek(0)
    return out.getvalue()


def pptx_bytes(m):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def add(title, bullets):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title
        frame = slide.placeholders[1].text_frame
        frame.clear()
        for i, bullet in enumerate(bullets):
            para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            para.text = bullet
            para.font.size = Pt(20)

    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Hypothetical Salesforce / HubSpot"
    slide.placeholders[1].text = "M&A transaction assessment | Illustrative investment committee case"
    add("Strategic rationale", [
        "CRM, marketing, sales and service software adjacency",
        "Potential cross-selling and enterprise customer expansion",
        "Diligence required on churn, roadmap, talent and regulatory risk",
    ])
    add("Valuation summary", [
        f"LTM revenue: USD {m['ltm_metrics']['revenue']:,.0f}m",
        f"DCF enterprise value: USD {m['dcf']['enterprise_value']:,.0f}m",
        f"DCF equity value: USD {m['dcf_equity_value']:,.0f}m",
        f"DCF value per share: USD {m['dcf_per_share']:,.2f}",
        f"Scenario offer price: USD {m['offer_price']:,.2f}",
    ])
    add("Market evidence", [
        f"Selected peer median EV / CY27E revenue: {m['peer_median']:.2f}x",
        f"Public comps EV range: USD {m['trading_range'][0]:,.0f}m – {m['trading_range'][1]:,.0f}m",
        f"Selected precedent EV range: USD {m['precedent_range'][0]:,.0f}m – {m['precedent_range'][1]:,.0f}m",
        "Precedent reference revenues are lagged fiscal years, not announcement-date LTM",
    ])
    add("Three statements and purchase accounting", [
        f"Combined-company pro forma total assets: USD {m['combined_pro_forma']['total_assets']:,.0f}m",
        f"Combined-company balance sheet check: USD {m['combined_pro_forma']['balance_sheet_check']:.6f}m",
        f"Illustrative goodwill: USD {m['ppa']['goodwill']:,.0f}m",
        f"Annual PPA amortisation: USD {m['ppa']['annual_amortisation']:,.0f}m",
        f"Maximum balance sheet check: USD {m['three_statement']['balance_sheet_check'].abs().max():.6f}m",
        "Fair values, useful lives and forecast drivers are scenario assumptions",
    ])
    add("Transaction economics and diligence", [
        f"Purchase equity consideration: USD {m['purchase_equity_value']:,.0f}m",
        f"Offer enterprise value: USD {m['offer_enterprise_value']:,.0f}m",
        f"Year 1 EPS impact: {m['accretion']['accretion_dilution_pct']:+.1f}%",
        "EPS accretion does not prove value creation; validate financing, churn, integration and synergies",
    ])
    out = BytesIO()
    prs.save(out)
    out.seek(0)
    return out.getvalue()
