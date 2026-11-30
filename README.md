# Annual Report Comparison Platform

# Project title: 
Annual Report Comparison & Analysis Platform.

# Project Overview

This project aims to compare and analyze the annual reports of three or more IT companies listed on the National Stock Exchange (NSE) of India.

The platform focuses on extracting comparable information from annual reports and making company analysis faster, more consistent and traceable to the original report pages.

# Problem Statement

Annual reports of IT companies can contain 200–400 pages of information. Comparing financial performance, employee statistics, client mix, geographical distribution, AI investments and business risks manually is time-consuming.

The challenge is to develop a solution that enables fast, like-for-like comparison of companies using information disclosed in their annual reports.

# Selected Companies
TSC
infosys
HCL

# Data Sources
TSC- https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/ar/annual-report-2025-2026.pdf

INFOSYS - https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf

HCL - https://www.hcltech.com/hcl-annual-report-2026/pdfs/Annual-Report-2025-26.pdf

# techstack

Language: Python
PDF Processing: PyMuPDFLoader, pdfplumber
Embeddings: BGE-M3
Vector Database: Qdrant
Search: BM25 and RRF
Reranking: BGE Reranker
LLM: DeepSeek API
Frontend: Streamlit + plotly 
Charts: Plotly

# How to run

```
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # skip the index URL if you have a GPU
pip install -r requirements.txt
cp .env.example .env                                   # then put your DeepSeek key in .env (never commit it)
# put the three PDFs in data/pdfs/ with the file names listed in config.py
python scripts/check_pdfs.py                           # all three must say OK
python ingest.py                                       # full ingest; slow on CPU, see docs/COLAB_INGEST.md
streamlit run app.py
pytest -q
```

`python ingest.py --max-pages 40` builds a quick development index. Only one process may open `qdrant_data/` at a time (stop Streamlit before ingesting or running the tests).

# What the app does

- **Q&A chatbot (DeepSeek):** answers only from retrieved PDF passages. Every claim has a citation with company, file, fiscal year, PDF page and an exact quote. The quote is verified against the retrieved passage, and figures in the answer must appear in a verified quote. Anything else returns "Not available in the reports." (unknown companies such as Wipro are refused before any search; an LLM failure shows an error and the passages, never a made-up answer).
- **Comparison charts:** revenue, operating margin, employees and voluntary attrition (bar, horizontal bar, KPI cards), a revenue-vs-margin bubble chart, and revenue by geography and by industry vertical (stacked bar or donut). Hover and tables show the PDF page and the quote. Units, fiscal years and definition differences are stated on the chart.
- Page numbers are PDF page indexes (1 = first page of the file), not the printed page labels.

# Current limits (honest status)

- Chart values in `metrics.json` were extracted from the PDF text by a script and are marked `human_verified: false` until a person opens each cited page and confirms. The chart shows a warning until then.
- The development index covers only PDF pages 1-40 per company until the full ingest is run, so the chatbot says "Not available" for content further into the reports.
- Definitions differ between companies (for example Infosys "adjusted" operating margin, HCLTech EBIT excluding a one-time charge, permanent-only headcounts); see the notes under each chart.
- Stage reports with test results and failed attempts: `STAGE0_REPORT.md` to `STAGE6_REPORT.md`; checkpoint summary: `REPORT.md`.
