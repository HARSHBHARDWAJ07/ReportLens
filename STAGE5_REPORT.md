# Stage 5 Report: Comparison chart (R1)

## Status: values extracted from the PDFs by script, **not yet checked by a person**
At the user's request a temporary script read the full PDFs, pulled four metrics (revenue, operating margin, employees, voluntary attrition) with the PDF page and an exact quote, verified each quote against the page text, wrote `metrics.json`, and was deleted. Nothing came from the LLM or from memory. Rows carry `human_verified: false` and the chart shows a warning until a person checks them and flips the flag.

| Metric | Company | Value | PDF page | Quote |
|---|---|---|---|---|
| Revenue (Rs crore) | TCS | 267,021 | 58 | Revenue from operations 267,021 100.0 4.6 255,324 |
| | Infosys | 178,650 | 10 | 1,78,650 cr Total revenues in fiscal 2026 |
| | HCLTech | 130,144 | 8 | Revenue for the year was Rs130,144 crores, a growth of 11.2% YoY |
| Operating margin (%) | TCS | 25.0 | 24 | TCS reported an operating margin of 25.0% |
| | Infosys | 21.0 (adjusted) | 26 | 21.0% Adjusted operating margin |
| | HCLTech | 17.2 (EBIT, excl. one-time) | 8 | EBIT* was at Rs22,397 crores, at 17.2% of revenue |
| Employees | TCS | 584,519 (permanent) | 119 | Total Permanent Employees 5,84,519 |
| | Infosys | 328,594 (group) | 84 | the Group employed 3,28,594 employees |
| | HCLTech | 227,181 (permanent) | 94 | our team comprises 227,181 employees across 60 countries |
| Voluntary attrition (%) | TCS | 13.7 | 55 | voluntary IT services attrition at 13.7% for FY 2026 |
| | Infosys | 12.6 | 144 | Permanent employees 13.2 11.6 12.6 (FY2026 total column) |
| | HCLTech | 12.5 | 94 | IT services voluntary attrition rate stands at 12.5% |

## Comparability caveats (also in the notes column)
- Operating margin: definitions differ. Infosys' headline is *adjusted* (reported consolidated is 20.3%, p81, after the Labour Codes charge); HCLTech's EBIT excludes the one-time Labour Codes impact; TCS reports 25.0% as stated.
- Employees: TCS and HCLTech are permanent staff (TCS total incl. other-than-permanent 6,17,437; HCLTech 237,098); Infosys is the group figure.
- Attrition: all voluntary, IT services; Infosys' figure is the BRSR table total with its footnote (excl. BPM, products and platforms).
- TCS p55 text extracts as "13. 7 %" (a PDF kerning artefact); the quote check ignores spacing.
- All three are FY2025-26, so no fiscal-year warning is raised.

## Charts built
Grouped bar, horizontal bar, KPI cards (per metric) and a revenue-vs-margin bubble chart sized by employees. Hover shows fiscal year and PDF page. Rendered headlessly for all 4 metrics x 3 chart types without errors; **not yet viewed in a real browser**.

## Gate
- [x] Three bars per metric, company labels, page + year in hover (headless render)
- [x] Every value has page, quote, verifier label
- [ ] A human opened each PDF page and confirmed (who/when): **pending**
- [x] Null/missing shows warning; mixed years show warning; unchecked rows show warning
- [x] Unit stated in caption
- [x] No number from the LLM or memory (script read the PDFs; temp script deleted)

## Added: revenue composition (geography and industry vertical)
Extracted the same way (temporary script, deleted; each row has a PDF page and an exact quote checked against the page text; marked `human_verified: false`). Shown as stacked bar or donut with categories harmonised across companies; the mapping is stated on the chart.
- Geography: TCS p69 (Rs crore table, UK + Continental Europe merged to Europe, Americas includes Latin America), Infosys p10 (shares), HCLTech p116 (table, USA only).
- Vertical: TCS p59 (segment table, percentages computed), Infosys p80 (segment table, percentages computed), HCLTech p95 (FY26 contributions).
- All six company/breakdown sets sum to 100.0-100.1%. Not offered: multi-year line charts (not in the problem statement; TCS p69 and Infosys p16 hold 5-10 year tables if wanted).
- Tests: 13 pass (adds sum-to-100 and merge checks). Browser check: stacked bar renders.
