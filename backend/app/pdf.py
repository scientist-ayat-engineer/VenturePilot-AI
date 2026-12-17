"""PDF export of the final startup strategy report (ReportLab)."""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PURPLE, DARK = colors.HexColor("#5b3fe0"), colors.HexColor("#1b1366")


def _esc(x):
    return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_pdf(result: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                            title="VenturePilot AI - Startup Strategy Report")
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], textColor=DARK, fontSize=24)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=PURPLE, spaceBefore=14)
    body = ParagraphStyle("b", parent=ss["BodyText"], leading=15)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, leading=11)
    story = []

    def para(t): story.append(Paragraph(_esc(t), body))
    def bullets(items):
        for i in items:
            story.append(Paragraph("&bull; " + _esc(i), body))
    def table(rows, widths=None, head=True):
        t = Table([[Paragraph(_esc(c), small) for c in r] for r in rows], colWidths=widths, repeatRows=1 if head else 0)
        st = [("GRID", (0, 0), (-1, -1), .4, colors.lightgrey), ("VALIGN", (0, 0), (-1, -1), "TOP")]
        if head:
            st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9e5ff")))
        t.setStyle(TableStyle(st))
        story.extend([t, Spacer(1, 6)])

    v, m, c, bm, f, s, p, rep = (result.get(k, {}) for k in
                                 ("validation", "market", "competitors", "business_model", "financials", "strategy", "pitch", "report"))
    sym = f.get("currency_symbol", "$")
    story += [Paragraph("VenturePilot AI", h1), Paragraph("Startup Strategy Report", ss["Heading2"]), Spacer(1, 8)]
    para(f"Idea: {result.get('idea', '')}")
    para(f"Success potential: {rep.get('success_potential')}% ({rep.get('verdict')}) | Market: ${rep.get('market_size_usd_billion')}B | "
         f"Investor interest: {rep.get('investor_interest')} | Generated: {rep.get('generated_at', '')}")
    story.append(Paragraph("Executive Summary", h2)); para(p.get("executive_summary", ""))
    story.append(Paragraph("1. Idea Validation", h2)); para(v.get("idea_summary", "")); para("Problem: " + v.get("problem_statement", ""))
    para("Target audience:"); bullets(v.get("target_audience", [])); para("Suggested improvements:"); bullets(v.get("improvements", []))
    sc = v.get("scores", {})
    table([["Market demand", "Feasibility", "Differentiation", "Monetization", "Execution risk"],
           [sc.get(k, "") for k in ("market_demand", "feasibility", "differentiation", "monetization", "execution_risk")]])
    table([["Risk", "Severity", "Mitigation"]] + [[r["risk"], r["severity"], r["mitigation"]] for r in v.get("risks", [])], [6 * cm, 2.2 * cm, 8.8 * cm])
    story.append(Paragraph("2. Market Research", h2))
    table([["TAM", "SAM", "SOM"], [m.get("tam", ""), m.get("sam", ""), m.get("som", "")]])
    para("Trends:"); bullets(m.get("trends", [])); para("Customer needs:"); bullets(m.get("customer_needs", [])); para("Opportunities:"); bullets(m.get("opportunities", []))
    if m.get("sources"):
        para("Live web sources:"); bullets([f"{x['title']} - {x['url']}" for x in m["sources"]])
    story.append(Paragraph("3. Competitor Analysis", h2))
    table([["Competitor", "Type", "Strengths", "Weaknesses"]] +
          [[x["name"] + (" (" + x["website"] + ")" if x.get("website") else ""), x["type"], "; ".join(x["strengths"]), "; ".join(x["weaknesses"])] for x in c.get("competitors", [])], [3.2 * cm, 1.8 * cm, 6 * cm, 6 * cm])
    para("Differentiation strategies:"); bullets(c.get("differentiation_strategies", []))
    if c.get("sources"):
        para("Live web sources:"); bullets([f"{x['title']} - {x['url']}" for x in c["sources"]])
    story.append(PageBreak()); story.append(Paragraph("4. Business Model", h2)); para("Model: " + bm.get("recommended_model", ""))
    para("Revenue streams:"); bullets(bm.get("revenue_streams", []))
    table([["Plan", "Price / month", "Features"]] + [[t["name"], f"{sym} {t['price_month']:,.0f}", "; ".join(t["features"])] for t in bm.get("pricing", [])], [3.5 * cm, 3 * cm, 10.5 * cm])
    para("Acquisition channels:"); bullets(bm.get("acquisition_channels", []))
    story.append(Paragraph("5. Financial Plan", h2))
    para(f"Startup cost: {sym} {f.get('total_startup_cost', 0):,} | Break-even customers: {f.get('break_even_customers')} | "
         f"First profitable month: {f.get('break_even_month')} | Payback month: {f.get('payback_month')} | Funding needed: {sym} {f.get('funding_needed', 0):,}")
    table([["Item", f"Cost ({f.get('currency', 'USD')})"]] + [[i["item"], f"{sym} {i['amount']:,.0f}"] for i in f.get("startup_costs", [])], [10 * cm, 4 * cm])
    table([["Month", "Customers", "Revenue", "Expenses", "Profit"]] +
          [[r["month"], r["customers"], f"{r['revenue']:,}", f"{r['expenses']:,}", f"{r['profit']:,}"] for r in f.get("forecast", [])[:12]])
    story.append(Paragraph("6. SWOT Analysis", h2)); sw = s.get("swot", {})
    table([["Strengths", "Weaknesses"], ["\n".join("- " + x for x in sw.get("strengths", [])), "\n".join("- " + x for x in sw.get("weaknesses", []))],
           ["Opportunities", "Threats"], ["\n".join("- " + x for x in sw.get("opportunities", [])), "\n".join("- " + x for x in sw.get("threats", []))]], head=False)
    story.append(Paragraph("7. Business Model Canvas", h2)); cv = s.get("canvas", {})
    keys = list(cv)
    table([[k.replace("_", " ").title() + ":\n" + "\n".join("- " + x for x in cv[k]) for k in keys[i:i + 3]] for i in range(0, len(keys), 3)], head=False)
    story.append(PageBreak()); story.append(Paragraph("8. Investor Pitch", h2))
    for label, key in (("Value proposition", "value_proposition"), ("Business strategy", "business_strategy"),
                       ("Go-to-market", "go_to_market"), ("Funding recommendation", "funding_recommendation")):
        story.append(Paragraph(label, ss["Heading3"])); para(p.get(key, ""))
    para(f"Funding ask: {sym} {p.get('funding_ask', 0):,.0f}")
    story.append(Paragraph("Pitch deck outline", ss["Heading3"]))
    for i, sl in enumerate(p.get("deck", []), 1):
        story.append(Paragraph(f"<b>Slide {i}: {_esc(sl['title'])}</b>", body)); bullets(sl["bullets"])
    doc.build(story)
    return buf.getvalue()
