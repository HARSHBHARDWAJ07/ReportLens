# Stage 6 Report: Tests, tuning and hardening (Commit 3)

Index: dev index (PDF pages 1-40 per company). `pytest -q`: **22 passed, 1 skipped** (about 6.5 minutes on CPU).

## Tests (`tests/test_qa.py`, `test_answer_unit.py`, `test_metrics.py`)
- 3 answerable (Infosys employees 3,28,594; HCLTech revenue $14.7B; TCS operating margin 25.0%): answered, citations carry company, file, fiscal year, PDF page, quote; evidence page matches.
- 3 refused (Wipro unknown company; TCS share price; Infosys CEO TV interview): "Not available in the reports.", reason given, no citations.
- Edge cases: page filter (all hits on that page), year mention (detected, not used as a filter), two companies named (hits from both only), empty/whitespace input (not_found), 2,000-word input (no crash).
- Unit: corrupted quote rejected, figure not in quote rejected, LLM failure gives status error, unknown company never calls the LLM.
- **Skipped:** three-company comparison ("one line per company, each with its own page") needs the full index; employee pages are beyond page 40. Re-run after the Colab ingest.

## Threshold
RERANK_MIN stays at **0.15**. Observed best scores: answerable 0.72-0.99 on the dev index; out-of-domain 0.001; TV interview 0.14; weak/absent-answer questions 0.1-0.2. The in-domain unanswerable "share price" scored 0.54, so it cannot be separated by score; the quote check and prompt handle it. Not tuned to a single question; re-tune with the full index.

## Wording change
Refusal text is now "Not available in the reports." (answer.py `NOT_FOUND`).

## Failed attempts (specific)
1. Full CPU ingestion about 1.5-3.5 s/chunk (hours) -> Colab route documented.
2. Table trigger 0.18 digit ratio missed Infosys p16 five-year table -> 0.10, plus stripped `(cid:NNNN)` glyph garbage from table cells.
3. PyMuPDF text on TCS pages fragmented into single letters -> pdfplumber fallback.
4. Relevance gate refused explicit page requests ("page 16", score 0.03) -> gate skipped when a page is named.
5. RERANK_IN=20 took 45-60 s per company on CPU -> 10.
6. Relying on the reranker score to refuse in-domain unanswerables (share price 0.54) -> LLM "found" flag plus quote and number verification.

## Open
- Full-index re-run of pytest, comparison test, threshold re-check.
- Real-browser click-through of the demo questions.
