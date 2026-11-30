# 4. How the project was developed, step by step

The work followed a staged plan. Each stage had an objective, tasks, a verification gate (checked before moving on) and a stage report committed to git. Commit messages followed the plan ("Stage 0: setup", and so on).

## Stage 0: Environment and foundation
**Goal:** a working repo, environment, secrets handling, config, and proof that the PDFs and the DeepSeek key work.
1. Inspected the existing repo (only a README). The three PDFs were already in `data/pdfs/`.
2. Created the folder layout (`data/pdfs`, `data/processed`, `scripts`, `tests`).
3. Wrote `.gitignore` (so `.env`, `qdrant_data/`, `data/pdfs/`, `__pycache__/`, `.venv/` are never committed), `.env.example`, `requirements.txt`, `config.py`.
4. Created a virtual environment and installed CPU PyTorch plus the dependencies.
5. Wrote `scripts/check_pdfs.py`: all three PDFs are readable text (about 2,800-3,300 characters per page), none is a scan.
6. Read the fiscal year from inside each PDF: all three are **FY2025-26, year ended 31 March 2026**, so the fiscal years are identical.
7. Wrote `scripts/test_llm.py`: DeepSeek replied using `deepseek-chat`.
8. Downloaded and loaded BGE-M3 and the reranker once.
- **Problem:** a guessed pin `transformers<4.50` broke FlagEmbedding (`unexpected keyword argument 'dtype'`). **Fix:** removed the pin and upgraded `datasets`.
- **Missing input:** the "blueprint" document the plan referred to was not in the repo, so the files were written from the stage description and README. This was flagged for the team to compare.

## Stage 1: Ingestion
**Goal:** PDFs become page-accurate chunks with metadata, embedded and stored.
1. Wrote `ingest.py`: `clean()` (joins hyphenated words, removes glyph garbage), `split_text()` (at most 1000 characters, never crossing a page), `table_chunks()` (header row repeated on every split piece), then embedding and storage.
2. Page numbers are stored 1-based (PDF index), not the printed label.
3. **Problem:** TCS text from PyMuPDF came out as "Ab out th e Report". **Fix:** detect fragmented pages (many single-letter words) and use pdfplumber text instead.
4. Dev run `--max-pages 40`: 541 chunks (TCS 221, Infosys 203, HCLTech 117), 541 Qdrant points, dimension 1024, min page 1, no hyphen splits, text chunks at most 999 characters. Spot checks confirmed chunk text appears on the cited PDF page.
5. **Problem:** only 2 table chunks were found; Infosys page 16 (five-year financials) was missed because its digit share (0.15) was under the 0.18 trigger. **Fix:** trigger lowered to 0.10, and `(cid:NNNN)` unmapped-font garbage is stripped from tables.
6. **Problem (the big one):** CPU embedding took about 1.5-3.5 seconds per chunk. The full set (about 6,500 chunks) would take hours. **Decision:** run the full ingest on a Colab GPU. Wrote `docs/COLAB_INGEST.md` and added `--from-vectors` so Qdrant can be rebuilt from copied-back vectors.
7. Added `.gitignore` entries for processed data and logs.

## Stage 2: Hybrid retrieval (Commit 1)
**Goal:** a question returns the right company and the right PDF page.
1. Wrote `retrieve.py`: company/page/year detection, a list of known other companies (Wipro, Cognizant...) that triggers `unknown_company` before any search, Qdrant filters, dense search, per-company BM25, RRF, reranker, relevance gate.
2. With no company named, each company is searched separately and 3 hits are kept per company. With one named, only that company is searched.
3. Wrote `scripts/find_metric_pages.py`, `try_questions.py`, `check_stage2.py`.
4. Results: "Wipro revenue" returns `unknown_company` instantly; Infosys employees found on page 10, HCLTech revenue on page 12, TCS operating margin on page 24 (text checked in the PDFs); the reranker-off mode runs without error; empty and very long input do not crash.
5. **Observation:** out-of-domain questions score about 0.001 and "TV interview" about 0.14, but "TCS share price" scored 0.54. A score alone cannot refuse in-domain unanswerable questions, which is why Stage 4 adds a quote check.
6. **Problems and fixes:** reranking 20 candidates took 45-60 s per company on CPU, so `RERANK_IN` became 10; explicit page requests ("page 16") were refused because their scores were low, so the relevance gate is skipped when a page is named; "Wipro vs TCS" now records `unknown=["Wipro"]`.

## Stage 3: REPORT.md checkpoint
Wrote `REPORT.md` with the eight standard headings, describing only what existed at that moment and labelling the rest as planned. It was committed after the planned 16:00 deadline (the real commit time is in git; it was not altered). Later it was rewritten to match the finished system.

## Stage 4: Answer engine and Q&A interface (Commit 2)
1. Wrote `answer.py`: a strict system prompt (use only the passages; every claim needs an exact quote; output JSON), `call_llm` (temperature 0, JSON mode, one retry), `quote_ok`, number verification, `refuse`, and a command-line mode.
2. Failure handling: any LLM exception returns status `error` with the passages still shown.
3. Wrote `app.py` with the Q&A and Sources tabs and demo buttons.
4. Wrote `tests/test_answer_unit.py` (stubbed LLM): corrupted quote rejected, wrong number rejected, API failure becomes `error`, unknown company never calls the LLM.
5. Real checks: three answerable questions answered with page-correct quotes (verified by script against the PDF text); share price and Wipro refused; a general-knowledge probe used no outside knowledge; a bad API key gave `status=error` with no crash.
6. Streamlit was tested headlessly with `AppTest`.

## Stage 5: Comparison chart
1. Wrote `metrics.py` and a `metrics.json` template with every value `null`; the chart tab shows "not filled in" warnings and refuses to plot unverified rows.
2. The team then asked for the values to be collected automatically. A **temporary script** read the full PDFs, pulled revenue, operating margin, employees and voluntary attrition for each company with page and exact quote, checked each quote against the page text, wrote `metrics.json`, and was **deleted afterwards**. Rows are marked `human_verified: false` so the chart warns until a person checks them.
3. Definition differences were found while reading the reports and are recorded in each row's note: Infosys' headline margin is "adjusted" (reported consolidated is 20.3%), HCLTech's EBIT excludes a one-time Labour Codes charge, and the TCS and HCLTech headcounts are permanent staff (HCLTech's 227,181 permanent plus 9,917 other gives 237,098).
4. Added chart types: bar, horizontal bar, KPI cards, and a revenue-vs-margin bubble chart.
5. Later, revenue by geography and by industry vertical was added the same way (TCS p69 and p59, Infosys p10 and p80, HCLTech p116 and p95). Categories are harmonised across companies (for example UK and Continental Europe merged into Europe) and the mapping is stated on the chart. Every company's shares sum to about 100%.
6. TCS vertical percentages computed from rupee-crore values match the percentages printed in the report.

## Stage 6: Tests, tuning and hardening (Commit 3)
1. Wrote `tests/test_qa.py` with 3 answerable and 3 unanswerable questions, edge cases and a comparison test that skips until the full index exists. Result: **22 passed, 1 skipped**.
2. `RERANK_MIN` stays at 0.15 (answerable 0.72-0.99, absent-answer 0.1-0.2). It is to be re-checked on the full index.
3. The refusal wording was changed to "Not available in the reports." and the Q&A tab became a chat interface with a "Clear chat" button.
4. Six specific failed attempts are recorded in `STAGE6_REPORT.md`.

## Local deployment and browser testing
Started the app with `streamlit run app.py` on `http://localhost:8501`. In a real browser: the chart tab renders; the Infosys employee question returns an answer with a citation; the share-price, Wipro and "CEO of TCS and capital of India" questions each return "Not available in the reports." Clicking a second demo button while one question is still running cancels the first (normal Streamlit behaviour).

## Publishing to GitHub
Before every push, the full git history was searched for the API key (zero hits) and it was confirmed that `.env`, the PDFs and `qdrant_data/` are not tracked. The README gained run instructions and honest limits, and `REPORT.md` was rewritten to about 300 words. The repository is `https://github.com/HARSHBHARDWAJ07/ReportLens`.

## What remains (Stage 7 and beyond)
1. Run the full ingest on Colab and copy `data/processed/` and `qdrant_data/` back; re-run `pytest` (including the skipped comparison test) and re-check the threshold.
2. A person opens each cited PDF page and sets `human_verified: true` in `metrics.json`.
3. Add member contributions, the source download date, and the demo script to the README; have a teammate do a fresh-clone run.
4. Optional: host the app (needs the full index and the key as a secret) and add multi-year trend charts (TCS p69 and Infosys p16 hold 5-10 year tables).
