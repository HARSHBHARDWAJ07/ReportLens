# 3. File guide: the use case of every file

## Core product (repo root)
| File | Use case |
|---|---|
| `config.py` | Single place for settings: paths, model names, chunk size, retrieval numbers (`DENSE_K`, `BM25_K`, `RERANK_IN`, `PER_COMPANY_K`, `RERANK_MIN`), the DeepSeek settings read from `.env`, and the **source register** `COMPANIES` (PDF file name, fiscal year, report title, URL for each company). |
| `ingest.py` | Turns PDFs into searchable data. Reads each page, cleans text (joins hyphenated line breaks, strips glyph garbage), splits into chunks of at most 1000 characters that never cross a page, extracts tables from number-heavy pages (header row repeated on split pieces), embeds with BGE-M3, and writes `chunks.jsonl`, `vectors.npy` and the Qdrant collection `annual_reports`. Options: `--max-pages N` (quick dev run), `--only COMPANY` (replaces the whole collection with that company), `--from-vectors` (rebuild Qdrant without re-embedding). |
| `retrieve.py` | The search engine. Detects company, page and year in the question; refuses unknown companies; runs dense search and BM25 per company; fuses with RRF; reranks; applies the relevance gate. Returns status `ok`, `not_found` or `unknown_company` plus the hits. |
| `answer.py` | The chatbot brain. Builds numbered passages, calls DeepSeek (temperature 0, JSON format, one retry on bad JSON), verifies each quote against its passage (`quote_ok`), verifies figures in the answer, and returns `answered`, `not_found`, `unknown_company` or `error`. Has a command-line mode: `python answer.py "question"`. |
| `app.py` | The Streamlit web app with three tabs: **Q&A** (chat, demo-question buttons, retrieved-passages expander), **Comparison chart** (metric charts, KPI cards, bubble chart, geography/vertical composition) and **Sources** (the source register). |
| `metrics.py` | Loads `metrics.json`, decides which rows can be plotted, and builds the warnings (not filled in, mixed units, mixed fiscal years, not yet checked by a person). Also flattens the geography/vertical breakdowns, merging sub-regions (for example UK + Continental Europe). |
| `metrics.json` | The chart data: for every value, the number, unit, fiscal year, PDF page, exact quote, a definition note, `verified_by` and `human_verified`. Plus `_breakdowns` for revenue by geography and vertical. **Not written by the LLM**; extracted from the PDF text by a script and awaiting human checking. |
| `requirements.txt` | Python dependencies (install CPU torch first if there is no GPU). |
| `.env.example` | Template for secrets: `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`. Copy to `.env` and add the real key. |
| `.gitignore` | Keeps secrets and big or private data out of git: `.env`, `qdrant_data/`, `data/pdfs/`, `.venv/`, `__pycache__/`, processed vectors and logs. |

## Documentation
| File | Use case |
|---|---|
| `README.md` | Project overview, data sources, tech stack, how to run, current limits. |
| `REPORT.md` | The roughly 300-word project report with the standard headings. |
| `STAGE0_REPORT.md` ... `STAGE6_REPORT.md` | One report per development stage: what was built, test output, scores and failed attempts (there is no Stage 3 report; that stage is `REPORT.md`). |
| `docs/COLAB_INGEST.md` | How to run the full ingest on a free Colab GPU and which folders to copy back (`data/processed/`, `qdrant_data/`). |
| `preparation/` | These notes. |

## Data folders
| Path | Use case | In git? |
|---|---|---|
| `data/pdfs/` | The three annual-report PDFs (names must match `config.py`) | No (ignored) |
| `data/processed/chunks.jsonl` | One JSON line per chunk with text and metadata | No |
| `data/processed/vectors.npy` | The 1024-dimension embeddings, same order as `chunks.jsonl` | No |
| `qdrant_data/` | The local Qdrant vector store | No |
| `Annual_report_docs/` | Where the PDFs were first committed before they were moved to `data/pdfs/`; the files are deleted locally and the deletion is not committed | History only |

## Scripts (`scripts/`): helpers, not part of the product
| File | Use case |
|---|---|
| `check_pdfs.py` | Stage 0 gate: confirms each PDF exists and has a real text layer (not a scan). Exit code 0 means all good. |
| `test_llm.py` | One DeepSeek call to prove the key, base URL and model name work. |
| `download_models.py` | Loads BGE-M3 and the reranker once so they are cached locally. |
| `inspect_chunks.py` | Stage 1 gate: counts chunks per company, page range, longest chunk, hyphen splits, sample tables and the Qdrant point count and dimension. |
| `find_metric_pages.py` | Lists candidate PDF pages per company for a metric, so a person can open and verify them: `python scripts/find_metric_pages.py "operating margin"`. |
| `try_questions.py` | Runs a set of questions through retrieval and prints status and scores (used for the Stage 2 report). |
| `check_stage2.py` | Stage 2 gate checks: company filtering, no-company search, page filter, empty and long input, reranker switched off. |
| `try_answers.py` | Runs questions through the full answer pipeline and prints status, answer and citations. |
| `smoke_app.py` | Headless Streamlit test: asks questions through the chat box. |
| `smoke_chart.py`, `smoke_chart_real.py` | Headless tests of the chart tab (synthetic data, then all real metrics and breakdowns). |

## Tests (`tests/`)
| File | Use case |
|---|---|
| `test_answer_unit.py` | Fast unit tests with a stubbed LLM: a valid quote is accepted; a corrupted quote is rejected; a number not in the quote is rejected; an LLM failure gives status `error`; an unknown company never calls the LLM. |
| `test_metrics.py` | Chart-data tests: null values warn, year and unit mismatches warn, missing quote or verifier blocks a row, unchecked rows warn, breakdowns sum to 100%, UK + Continental Europe merge. |
| `test_qa.py` | End-to-end tests (need the index, models and the API key): 3 answerable questions, 3 refusals, page filter, year handling, two companies named, empty and very long input, and a three-company comparison that is skipped until the full index exists. About 6 minutes on CPU. |
| `__init__.py` | Marks the folder as a package. |

## Local files that are not part of the project
`.env` (your real key, ignored), `.venv/` (virtual environment), `ingest_dev.*`, `models_download.*`, `streamlit.*` (logs, ignored), `.pytest_cache/`, `__pycache__/`, `.vscode/` (editor settings), and an empty stray file named `env-example` that can be deleted.
