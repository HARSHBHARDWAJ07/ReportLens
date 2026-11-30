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
    if "q" not in st.session_state:
        st.session_state.q = ""
    st.write("Try a demo question:")
    cols = st.columns(len(DEMO_QUESTIONS))
    for col, dq in zip(cols, DEMO_QUESTIONS):
        if col.button(dq, use_container_width=True):
            st.session_state.q = dq
    question = st.text_input("Your question", key="q")
    if st.button("Ask", type="primary") and question.strip():
        with st.spinner("Searching the reports..."):
            res = answer(question.strip())
        if res["status"] == "answered":
            st.success(res["answer"])
            st.subheader("Citations")
            for c in res["citations"]:
                st.markdown(f"**{c['company']}** | `{c['file']}` | {c['fiscal_year']} | **PDF page {c['page']}**")
                st.markdown(f"> {c['quote']}")
        elif res["status"] == "error":
            st.error(f"Could not generate an answer. {res['reason']}")
        else:
            st.warning(NOT_FOUND)
            st.caption(f"Reason: {res['reason']}")
        show_passages(res["passages"])

with tab_chart:
    all_metrics = {k: v for k, v in metrics_mod.load().items() if not k.startswith("_")}
    key = st.selectbox("Metric", list(all_metrics), format_func=lambda k: all_metrics[k]["label"])
    metric = all_metrics[key]
    prep = metrics_mod.prepare(metric)
    for w in prep["warnings"]:
        st.warning(w)
    if prep["rows"]:
        df = pd.DataFrame(prep["rows"])
        fig = px.bar(df, x="company", y="value", text="value", color="company",
                     custom_data=["page", "fiscal_year", "unit", "verified_by"],
                     labels={"value": f"{metric['label']} ({metric['unit']})", "company": ""})
        fig.update_traces(hovertemplate="<b>%{x}</b><br>%{y} %{customdata[2]}<br>%{customdata[1]}, PDF page %{customdata[0]}"
                                        "<br>verified by %{customdata[3]}<extra></extra>")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"{metric['label']} in {metric['unit']}. Hover a bar for the fiscal year and PDF page. "
                   "Values were typed by a person from the PDF; pages are PDF indexes, not printed labels.")
        st.dataframe(df[["company", "value", "unit", "fiscal_year", "page", "quote", "verified_by"]], hide_index=True)
    else:
        st.info("No verified values yet. Fill metrics.json from the PDFs (see scripts/find_metric_pages.py for candidate pages).")

with tab_src:
    st.write("Source register. Page numbers in citations are PDF page indexes (1 = first page of the file), not printed page labels.")
    st.table([{"Company": k, "Report": v["report_title"], "Fiscal year": v["fiscal_year"],
               "File": v["pdf"], "URL": v["url"]} for k, v in config.COMPANIES.items()])
