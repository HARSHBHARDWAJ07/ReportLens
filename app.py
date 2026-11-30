"""ReportLens Streamlit app: Q&A with verified citations, comparison chart (Stage 5), sources."""
import pandas as pd
import plotly.express as px
import streamlit as st

import config
import metrics as metrics_mod
from answer import NOT_FOUND, answer

st.set_page_config(page_title="ReportLens", layout="wide")
st.title("ReportLens")
st.caption("Questions answered only from the three annual reports, with the PDF page and an exact quote for every claim.")

# EDIT: hand-checked demo questions (answerable first, then refusals).
DEMO_QUESTIONS = [
    "How many employees does Infosys have?",
    "What was HCLTech's revenue in US dollars?",
    "What was TCS's operating margin?",
    "What is the current share price of TCS?",
    "What is Wipro's total revenue?",
]

tab_qa, tab_chart, tab_src = st.tabs(["Q&A", "Comparison chart", "Sources"])


def show_passages(passages):
    with st.expander(f"Retrieved passages ({len(passages)})", expanded=False):
        if not passages:
            st.write("No passages were retrieved (the question was stopped before search).")
        for p in passages:
            st.markdown(f"**{p['company']}**, PDF page {p['page']}, {p['chunk_type']}, relevance {p['score']:.2f}")
            st.text(p["text"])


with tab_qa:
    st.caption("Chat with the reports. Every answer is built only from retrieved PDF passages and cites the PDF page and an exact quote. "
               f"Anything the reports do not contain is answered with \"{NOT_FOUND}\" Each question is answered on its own "
               "(no memory of earlier turns).")
    if "msgs" not in st.session_state:
        st.session_state.msgs = []
    cols = st.columns(len(DEMO_QUESTIONS))
    clicked = None
    for col, dq in zip(cols, DEMO_QUESTIONS):
        if col.button(dq, use_container_width=True):
            clicked = dq
    typed = st.chat_input("Ask about TCS, Infosys or HCLTech annual reports...")
    question = (typed or clicked or "").strip()
    if question:
        with st.spinner("Searching the reports..."):
            res = answer(question)
        st.session_state.msgs.append({"q": question, "res": res})

    for m in st.session_state.msgs:
        with st.chat_message("user"):
            st.write(m["q"])
        with st.chat_message("assistant"):
            res = m["res"]
            if res["status"] == "answered":
                st.write(res["answer"])
                for c in res["citations"]:
                    st.markdown(f"**{c['company']}** | `{c['file']}` | {c['fiscal_year']} | **PDF page {c['page']}**")
                    st.markdown(f"> {c['quote']}")
            elif res["status"] == "error":
                st.error(f"Could not generate an answer. {res['reason']}")
            else:
                st.write(NOT_FOUND)
                st.caption(f"Reason: {res['reason']}")
            show_passages(res["passages"])
    if st.session_state.msgs and st.button("Clear chat"):
        st.session_state.msgs = []
        st.rerun()

with tab_chart:
    all_metrics = {k: v for k, v in metrics_mod.load().items() if not k.startswith("_")}
    c1, c2 = st.columns([2, 1])
    key = c1.selectbox("Metric", list(all_metrics), format_func=lambda k: all_metrics[k]["label"])
    kind = c2.radio("Chart type", ["Bar", "Horizontal bar", "KPI cards"], horizontal=True)
    metric = all_metrics[key]
    prep = metrics_mod.prepare(metric)
    for w in prep["warnings"]:
        st.warning(w)
    if prep["rows"]:
        df = pd.DataFrame(prep["rows"])
        df["note"] = df.get("note", "")
        unit = metric["unit"]
        if kind == "KPI cards":
            for col, (_, r) in zip(st.columns(len(df)), df.iterrows()):
                col.metric(r["company"], f"{r['value']:,.1f} {unit}" if r["value"] % 1 else f"{r['value']:,.0f} {unit}",
                           help=f"{r['fiscal_year']}, PDF page {r['page']}: {r['quote']}")
                col.caption(f"PDF page {r['page']}")
        else:
            horiz = kind == "Horizontal bar"
            fig = px.bar(df, x="value" if horiz else "company", y="company" if horiz else "value", text="value",
                         color="company", orientation="h" if horiz else "v",
                         custom_data=["page", "fiscal_year", "unit", "verified_by"],
                         labels={"value": f"{metric['label']} ({unit})", "company": ""})
            fig.update_traces(texttemplate="%{text:,.1f}", hovertemplate="<b>%{x}</b><br>%{y} %{customdata[2]}<br>%{customdata[1]}, "
                              "PDF page %{customdata[0]}<br>%{customdata[3]}<extra></extra>" if not horiz else
                              "<b>%{y}</b><br>%{x} %{customdata[2]}<br>%{customdata[1]}, PDF page %{customdata[0]}"
                              "<br>%{customdata[3]}<extra></extra>")
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        st.caption(f"{metric['label']} in {unit}. Hover for fiscal year and PDF page. Pages are PDF indexes, not printed labels. "
                   "Definitions differ between companies; see the notes column.")
        st.dataframe(df[["company", "value", "unit", "fiscal_year", "page", "quote", "note", "verified_by"]], hide_index=True)
        notes = [f"**{r['company']}**: {r['note']}" for r in prep["rows"] if r.get("note")]
        if notes:
            st.markdown("**Definitions and caveats**  \n" + "  \n".join(notes))
    else:
        st.info("No verified values yet. Fill metrics.json from the PDFs (see scripts/find_metric_pages.py for candidate pages).")

    st.divider()
    st.subheader("Revenue composition")
    bds = metrics_mod.load_breakdowns()
    if bds:
        bkey = st.radio("Breakdown", list(bds), format_func=lambda k: bds[k]["label"], horizontal=True)
        bsec = bds[bkey]
        bkind = st.radio("Chart type", ["Stacked bar", "Donut"], horizontal=True, key="bkind")
        bdf = pd.DataFrame(metrics_mod.breakdown_frame(bsec))
        if not bdf["human_verified"].all():
            st.warning("Not yet checked by a person: " + ", ".join(sorted(bdf[~bdf["human_verified"]]["company"].unique()))
                       + ". Shares were extracted from the PDF text by a script; open the cited pages to confirm.")
        years = {c["fiscal_year"] for c in bsec["companies"].values()}
        if len(years) > 1:
            st.warning("Fiscal years differ between companies: " + ", ".join(sorted(years)))
        cats = [c for c in bsec["categories"] if c in set(bdf["category"])]
        if bkind == "Stacked bar":
            bfig = px.bar(bdf, x="company", y="value", color="category", category_orders={"category": cats},
                          text="value", custom_data=["category", "pages"], labels={"value": "% of revenue", "company": ""})
            bfig.update_traces(texttemplate="%{text:.1f}%", hovertemplate="<b>%{x}</b><br>%{customdata[0]}: %{y}%"
                               "<br>PDF page %{customdata[1]}<extra></extra>")
            st.plotly_chart(bfig, use_container_width=True)
        else:
            dcols = st.columns(len(config.COMPANIES))
            for col, co in zip(dcols, config.COMPANIES):
                d = bdf[bdf["company"] == co]
                dfig = px.pie(d, names="category", values="value", hole=0.5, title=co, category_orders={"category": cats},
                              custom_data=["pages"])
                dfig.update_traces(hovertemplate="%{label}: %{value}%<br>PDF page %{customdata[0]}<extra></extra>")
                dfig.update_layout(showlegend=False, margin=dict(t=40, b=0, l=0, r=0))
                col.plotly_chart(dfig, use_container_width=True)
        st.caption(f"{bsec['label']} as % of FY2025-26 revenue. Categories are harmonised across companies; "
                   "where the reports split differently the mapping is stated below. Pages are PDF indexes.")
        st.markdown("**Mapping notes**  \n" + "  \n".join(f"**{co}**: {c['note']}" for co, c in bsec["companies"].items()))
        with st.expander("Source rows (page and exact quote for every share)"):
            st.dataframe(bdf[["company", "category", "value", "pages", "sources"]], hide_index=True)

    st.divider()
    st.subheader("Revenue vs operating margin (bubble size = employees)")
    try:
        rev, mar, emp = (metrics_mod.prepare(all_metrics[k])["rows"] for k in ("revenue", "operating_margin", "employees"))
        by = lambda rows: {r["company"]: r for r in rows}
        rev, mar, emp = by(rev), by(mar), by(emp)
        common = [c for c in config.COMPANIES if c in rev and c in mar and c in emp]
        if common:
            bdf = pd.DataFrame([{"company": c, "revenue": rev[c]["value"], "margin": mar[c]["value"],
                                 "employees": emp[c]["value"],
                                 "pages": f"revenue p{rev[c]['page']}, margin p{mar[c]['page']}, employees p{emp[c]['page']}"}
                                for c in common])
            bfig = px.scatter(bdf, x="revenue", y="margin", size="employees", color="company", hover_name="company",
                              hover_data={"pages": True, "revenue": ":,.0f", "margin": ":.1f", "employees": ":,.0f"},
                              size_max=60, labels={"revenue": "Revenue (₹ crore)", "margin": "Operating margin (%)"})
            st.plotly_chart(bfig, use_container_width=True)
            st.caption("Margins use each company's headline definition (see notes above); headcounts are permanent/group employees as noted.")
        else:
            st.info("Needs revenue, operating margin and employees for at least one company.")
    except KeyError:
        st.info("Bubble chart needs the revenue, operating_margin and employees metrics in metrics.json.")

with tab_src:
    st.write("Source register. Page numbers in citations are PDF page indexes (1 = first page of the file), not printed page labels.")
    st.table([{"Company": k, "Report": v["report_title"], "Fiscal year": v["fiscal_year"],
               "File": v["pdf"], "URL": v["url"]} for k, v in config.COMPANIES.items()])
