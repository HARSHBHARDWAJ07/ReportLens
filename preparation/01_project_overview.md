# 1. Project overview

## The problem
Annual reports of IT companies run to 300-460 pages. Comparing revenue, margins, headcount, attrition, client mix and risks by hand is slow, and a summary is only useful if every number can be traced back to the page it came from.

## What ReportLens is
A system that compares the FY2025-26 annual reports of three NSE-listed IT companies (**TCS, Infosys, HCLTech**) and offers two things:

1. **A question-answering chatbot** that answers only from the PDFs. Every claim carries the company, file, fiscal year, PDF page and an exact quote. If the reports do not contain the answer, it says "Not available in the reports."
2. **Comparison charts** where every value carries the PDF page it came from, with units, fiscal years and definition differences stated.

## The central rule: no invented answers
The design is built around refusing to guess:

- The LLM only sees passages retrieved from the PDFs.
- It must return an exact quote for each claim; the code checks that the quote really appears in the retrieved passage (after ignoring spacing and punctuation). A quote that fails the check removes the answer.
- Numbers in the answer must also appear in a verified quote.
- Questions about companies we have no report for (for example Wipro) are refused before any search.
- If the LLM call fails, the app shows an error and the retrieved passages, never an answer.
- Each question is answered on its own; earlier chat turns are not fed back, so earlier answers cannot leak into later ones.

## How a question flows through the system
```
question
  -> detect company / page / year in the text              (retrieve.py)
  -> unknown company?  stop: "unknown_company"
  -> embed the question with BGE-M3
  -> for each company: dense search (Qdrant) + BM25 keyword search
  -> fuse the two rankings with RRF
  -> rerank the top candidates with the BGE reranker; keep top 3 per company
  -> best score below threshold?  stop: "not_found"
  -> send numbered passages to DeepSeek, ask for JSON {found, answer, citations}
  -> verify every quote against its passage; verify every figure against the quotes
  -> answer with citations, or "Not available in the reports." with the reason   (answer.py)
  -> show in the chat with a "Retrieved passages" expander                         (app.py)
```

## How the charts work
`metrics.json` holds each value with its PDF page, an exact quote, the fiscal year, a note on its definition and a `human_verified` flag. `metrics.py` validates rows (a row without a value, page, quote or verifier label is not plotted) and builds warnings for mixed units, mixed fiscal years and values nobody has checked yet. `app.py` draws them with Plotly.

Charts available: bar, horizontal bar and KPI cards for revenue, operating margin, employees and voluntary attrition; a revenue-vs-margin bubble chart sized by employees; and revenue by geography and by industry vertical as stacked bars or donuts.

## Honest status
Done and tested: ingestion code, hybrid retrieval, the chatbot, the charts, 22 end-to-end tests passing (1 skipped) plus unit tests.

Not finished:
- **Full ingest.** The index currently covers only PDF pages 1-40 per company because embedding on CPU is too slow. The Colab route is documented in `docs/COLAB_INGEST.md`. Until it is run, the chatbot answers "Not available" for content on later pages. This is correct for the index but not for the reports.
- **Human verification.** All 12 chart values and the geography and vertical shares were extracted from the PDF text by script. They are marked unverified and the chart says so until a person opens each page.
- **Hosted deployment.** The app runs locally (`streamlit run app.py`); it is not on a public host.
- **Team details.** Member contributions and the report download date are for the team to add.
