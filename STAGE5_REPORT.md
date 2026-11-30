# Stage 5 Report: Comparison chart (R1)

## Status: built, **waiting on human-entered values**
`metrics.json` has the `operating_margin` template with every value `null`. No number was filled from the LLM or from memory.

## Candidate pages for "operating margin" (from `scripts/find_metric_pages.py`, dev index = first 40 pages)
| Company | Candidate PDF pages | Note |
|---|---|---|
| TCS | 24 | passage "In FY 2026, TCS reported an operating margin of ..." (also quoted by the Q&A) |
| Infosys | 26 (score 0.99), 35, 34 | financial pages; the operating-margin figure may be beyond page 40, so check the report's financial highlights |
| HCLTech | 8, 12 | low confidence; margin may be outside the first 40 pages. Search the full PDF |

The full ingest (Colab) will give better candidates; rerun the script afterwards.

## Human steps still needed
For each company: open the PDF at the page, type `value`, `page` (PDF index), exact `quote`, your name in `verified_by`; confirm unit and fiscal year. Record who and when below.

| Company | Value | Unit | Year | PDF page | Verified by / when |
|---|---|---|---|---|---|
| TCS | | % | FY2025-26 | | |
| Infosys | | % | FY2025-26 | | |
| HCLTech | | % | FY2025-26 | | |

## What was built and checked
- `metrics.py`: loads metrics.json; a row is plotted only if value, page, quote and verified_by are all set; warnings for missing rows, mixed units, mixed fiscal years.
- Chart tab (`app.py`): metric selector, warnings, Plotly bar with fiscal year, PDF page, unit and verifier in the hover, table with quotes, unit in the caption.
- Tests (`tests/test_metrics.py`, 4 pass): null warning, year and unit mismatch warnings, missing quote/verifier blocks a row, shipped JSON loads.
- Headless render (`scripts/smoke_chart.py`): empty template shows three "not filled in" warnings and no bars; synthetic TEST data (temp file, not in the repo data) draws a chart and raises the year-mismatch warning.

## Gate
- [ ] Three bars with real values (needs humans)
- [ ] Every value has page, quote, verified_by (needs humans)
- [ ] Human opened each PDF page (needs humans)
- [x] Null values show the 'not filled in' warning; mixed years show the year warning
- [x] Unit is stated in the caption and hover
- [x] No number in metrics.json came from the LLM or from memory (all null)

## Note
Unit mismatch is warned about, not auto-converted. Margins are all percentages, so none expected for this metric.
