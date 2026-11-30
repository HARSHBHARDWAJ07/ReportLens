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


# Project structure

```
ReportLens/
├── app.py                    Streamlit web app (Q&A chat, comparison charts, sources)
├── answer.py                 Chatbot: DeepSeek answers with verified quotes, or "Not available"
├── retrieve.py               Hybrid search: filters + dense + BM25 + RRF + reranker + relevance gate
├── ingest.py                 PDFs -> page-accurate chunks -> BGE-M3 embeddings -> Qdrant + chunks.jsonl
├── metrics.py                Loads/validates chart data and builds warnings
├── metrics.json              Chart values with PDF page, exact quote, definition notes, verification flag
├── config.py                 Settings and the source register (company, PDF, fiscal year, title, URL)
├── requirements.txt          Python dependencies
├── .env.example              Template for secrets (copy to .env; .env is git-ignored)
├── .gitignore                Keeps .env, PDFs, vector store, venv and logs out of git
├── README.md                 This file
├── REPORT.md                 ~300-word project report
├── STAGE0_REPORT.md ...      One report per development stage (0, 1, 2, 4, 5, 6)
├── data/
│   ├── pdfs/                 The three annual-report PDFs (git-ignored; add them yourself)
│   └── processed/            chunks.jsonl and vectors.npy (git-ignored; created by ingest.py)
├── qdrant_data/              Local vector store (git-ignored; created by ingest.py)
├── docs/
│   └── COLAB_INGEST.md       Running the full ingest on a free Colab GPU
├── preparation/              Study notes: overview, tech stack, file guide, build steps, demo Q&A
├── scripts/                  Helper and check scripts (not part of the product)
└── tests/                    pytest suites
```

# What each file is for

## Core application
| File | Purpose and use case |
|---|---|
| `config.py` | One place for all settings: paths, model names, chunk size, retrieval numbers (`DENSE_K`, `BM25_K`, `RERANK_IN`, `PER_COMPANY_K`, `RERANK_MIN`), DeepSeek settings read from `.env`, and the `COMPANIES` source register. Change thresholds here. |
| `ingest.py` | Builds the searchable index. Cleans page text, splits it into chunks of at most 1000 characters that never cross a page, extracts tables from number-heavy pages, embeds with BGE-M3, writes `chunks.jsonl`, `vectors.npy` and the Qdrant collection `annual_reports`. Flags: `--max-pages N` (quick dev run), `--only COMPANY` (replaces the whole collection), `--from-vectors` (rebuild Qdrant without re-embedding). |
| `retrieve.py` | Finds the right passages. Detects company, page and fiscal year in the question, refuses unknown companies before searching, runs dense and BM25 search per company, fuses with RRF, reranks, and returns status `ok`, `not_found` or `unknown_company`. |
| `answer.py` | The chatbot. Sends numbered passages to DeepSeek (temperature 0, JSON output), checks every quote against its passage and every figure against the quotes, and returns `answered`, `not_found`, `unknown_company` or `error`. CLI: `python answer.py "question"`. |
| `app.py` | The Streamlit interface with three tabs: Q&A chat (demo buttons, retrieved-passages expander), Comparison chart (bar, horizontal bar, KPI cards, bubble chart, revenue by geography and vertical), and Sources. |
| `metrics.py` | Decides which chart rows are plottable and generates warnings (missing value, mixed units or fiscal years, not yet checked by a person); flattens geography/vertical breakdowns. |
| `metrics.json` | Chart data. Each value has its PDF page, an exact quote, the fiscal year, a definition note and `human_verified`. Values were extracted from the PDF text, not generated by the LLM, and stay marked unverified until a person confirms them. |

## Configuration and housekeeping
| File | Purpose |
|---|---|
| `requirements.txt` | Dependencies. Install CPU PyTorch first if there is no GPU. |
| `.env.example` | Placeholder for `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`. |
| `.gitignore` | Excludes `.env`, `data/pdfs/`, `qdrant_data/`, processed vectors, `.venv/`, caches and logs. |

## Documentation
| File | Purpose |
|---|---|
| `REPORT.md` | Short project report (approach, tools, constraints, assumptions, design decisions, AI support, prior work, failed attempts). |
| `STAGE*_REPORT.md` | Per-stage evidence: outputs, scores, failed attempts. |
| `docs/COLAB_INGEST.md` | Colab GPU route for the full ingest and which folders to copy back. |
| `preparation/` | Explanations for demos and viva: overview, tech stack, file-by-file guide, step-by-step development, likely questions. |

## Scripts (`scripts/`)
| File | Purpose |
|---|---|
| `check_pdfs.py` | Confirms each PDF exists and has a real text layer (not a scan). |
| `test_llm.py` | One DeepSeek call to prove the key and model work. |
| `download_models.py` | Loads BGE-M3 and the reranker once so they are cached. |
| `inspect_chunks.py` | Checks `chunks.jsonl` and the Qdrant collection: counts per company, page range, chunk lengths, point count and dimension. |
| `find_metric_pages.py` | Lists candidate PDF pages per company for a metric, for a person to verify. |
| `try_questions.py`, `check_stage2.py` | Retrieval checks and score tables. |
| `try_answers.py` | Runs questions through the full answer pipeline. |
| `smoke_app.py`, `smoke_chart.py`, `smoke_chart_real.py` | Headless Streamlit checks of the chat and chart tabs. |

## Tests (`tests/`)
| File | Purpose |
|---|---|
| `test_answer_unit.py` | Fast tests with a stubbed LLM: corrupted quote rejected, wrong number rejected, API failure becomes `error`, unknown company never calls the LLM. |
| `test_metrics.py` | Chart-data tests: warnings, blocked rows, breakdowns sum to 100%, region merging. |
| `test_qa.py` | End-to-end tests (need the index, models and API key; about 6 minutes on CPU): 3 answerable, 3 refused, page and year handling, two companies, empty and long input. |

More detail on every file, the tech stack and how the project was built step by step is in [`preparation/`](preparation/README.md).
