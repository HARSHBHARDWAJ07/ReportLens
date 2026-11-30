# Stage 2 Report: Hybrid retrieval (Commit 1)

Index used: the **dev index (PDF pages 1-40 per company, 541 chunks)**. Scores and some "not found" results will change after the full ingest.
Scores are BGE reranker sigmoid scores (0..1). RERANK_MIN currently 0.15.

| Question | Status | Top company | Top page | Top score |
|---|---|---|---|---|
| What is Wipro revenue? | unknown_company (0.0 s, no search) | - | - | - |
| How many employees does Infosys have? | ok | Infosys | 10 (3,28,594 employees) | 0.998 |
| revenue of HCLTech | ok | HCLTech | 8 (p12 also in top 3: $14.7B) | 0.998 |
| operating margin of TCS | ok | TCS | 24 (operating margin text) | 0.999 |
| What is the total revenue of TCS? | ok | TCS | 5 | 0.808 |
| attrition rate of Infosys | ok (weak) | Infosys | 35 | 0.196 (answer not in first 40 pages) |
| total revenue (no company) | ok | Infosys / HCLTech / TCS (3 hits each) | 33 / 6 / 35 | 0.693 / 0.410 / 0.287 |
| what is on page 16 of Infosys report | ok (relevance gate skipped when a page is named) | Infosys | 16 | 0.031 |
| What is Wipro's revenue and how does it compare to TCS? | not_found; `unknown=["Wipro"]` recorded, TCS searched only | TCS | 14 | 0.111 |
| What is the current share price of TCS? (unanswerable) | ok  **(should be refused)** | TCS | 5 | 0.539 |
| Did the Infosys CEO give a TV interview last week? (unanswerable) | not_found | Infosys | 15 | 0.138 |
| recipe for butter chicken (out of scope) | not_found | HCLTech | 18 | 0.001 |

Page numbers checked by text search in the PDFs at that 1-based PDF page: Infosys p10, HCLTech p12, TCS p24 all contain the expected text. A human should still open them.

## Observations
- Score gap: out-of-domain (0.001) and "event" questions (0.14) score far below answerable ones (0.7-0.99). But **"share price of TCS" scored 0.54**, as high as a weak real answer, because the report talks about TCS and shares. So RERANK_MIN alone cannot catch in-domain unanswerables; Stage 4's quote check must do that.
- Weak answers sit at 0.1-0.3 (attrition 0.196, no-company TCS 0.287). A threshold of 0.15 is close to that band; revisit after the full ingest.
- Page filter works (all hits on page 16). Year detection only records the year (reports also contain prior-year figures, so it does not filter). The cited page is the 1-based PDF index, not the printed label (Infosys prints 2 page numbers per spread).
- Checks: status `unknown_company` returns in about 0 s before any model loads; company-specific questions return only that company; no-company questions return PER_COMPANY_K (3) hits from each of the three; `USE_RERANKER=0` runs without error (0.4 s); empty input returns not_found; a very long input does not crash.
- **Speed:** reranking on CPU is slow (about 15-35 s per company pass at RERANK_IN=10; 100 s for a no-company question). It was 45-60 s per company at RERANK_IN=20. This needs a GPU or a smaller RERANK_IN for a usable demo. Noted as the main Stage 4/6 risk.

## Failed attempts so far
1. CPU embedding of the full corpus (hours) -> moved to Colab.
2. Digit-ratio table trigger of 0.18 missed Infosys p16 -> 0.10.
3. First relevance gate refused explicit page requests ("page 16") -> gate skipped when a page is named.
