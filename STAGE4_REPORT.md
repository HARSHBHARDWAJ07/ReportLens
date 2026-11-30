# Stage 4 Report: Answer engine and Q&A UI (Commit 2)

Index: dev index (PDF pages 1-40 per company). Model: `deepseek-chat` (served as `deepseek-flash`), temperature 0, JSON response format, one retry on bad JSON.

| # | Question | Status | Answer | Citation (company, file, FY, PDF page) | Problem |
|---|---|---|---|---|---|
| 1 | How many employees does Infosys have? | answered | 3,28,594 employees as of March 31, 2026 | Infosys, infosys-ar-26.pdf, FY2025-26, p40, "3,28,594 employees on a consolidated basis as of March 31, 2026" | none (also on p10) |
| 2 | What was HCLTech's revenue in US dollars? | answered | $14.7B in FY2025-26 | HCLTech, Annual-Report-2025-26-HCL.pdf, FY2025-26, p12, "Revenue $14.7B" | none |
| 3 | What was TCS's operating margin? | answered | 25.0% in FY 2026 | TCS, annual-report-2025-2026-TCS.pdf, FY2025-26, p24, "In FY 2026, TCS reported an operating margin of 25.0%" | none |
| 4 | What is the current share price of TCS? | not_found | Not available in the reports. | - | the reranker scored it 0.54 (see Stage 2); the LLM correctly said not found. Passages shown. |
| 5 | What is Wipro's total revenue? | unknown_company | Not available in the reports. | - | no passages: the question is stopped before search by design (UI says so) |
| 6 | Which year was Infosys founded and by whom? (general-knowledge probe) | answered (partial) | "established in 1981. The passages do not name the founders." | Infosys p10, "Established in 1981, from a capital of US$250" | No outside knowledge used: the founders were not supplied. |

## Gate
- [x] Answerable: status answered, citation has company, file, fiscal year, PDF page and quote.
- [x] Quote check by script: all three quotes (p40, p12, p24) are found in the PDF text of that page. A **human should still open one page**.
- [x] Out-of-scope and unknown-company refuse with "Not available in the reports." and a reason. Passages are visible for the share-price question; for unknown company none exist because nothing is searched.
- [x] Corrupted quote: `tests/test_answer_unit.py::test_corrupted_quote_is_rejected` passes (answer becomes not_found, passages kept). Also: a figure not present in the quote is rejected; unknown company never calls the LLM.
- [x] Bad API key: real run gives `status=error` (AuthenticationError), passages still shown, no crash.
- [x] No outside knowledge: probe #6 above.
- [~] UI: tested headless with Streamlit's AppTest (answerable shows the answer + passages expander; unknown company shows the warning + expander). **Not yet clicked through in a real browser**.

## Notes
- Besides the quote check, `answer.py` rejects an answer whose numbers (decimals, grouped, 4+ digits, not years) are not in a verified quote.
- Each answer takes about 20-60 s on CPU (reranker); the Stage 2 speed risk stands.
- Demo buttons use questions 1-5 above (marked EDIT in `app.py`); only 1-3 have been human-checkable so far.
- Comparison chart tab is a placeholder until Stage 5.
