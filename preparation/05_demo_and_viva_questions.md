# 5. Demo order and likely questions

## Suggested demo (about 5 minutes)
Start the app: `streamlit run app.py` (first question loads the models, about a minute on CPU).

1. **Sources tab:** show the three reports, fiscal years and URLs.
2. **Q&A, answerable:** "How many employees does Infosys have?" Show the citation (company, file, fiscal year, PDF page, quote), then open "Retrieved passages".
3. **Q&A, answerable:** "What was TCS's operating margin?" and "What was HCLTech's revenue in US dollars?"
4. **Q&A, refusals:** "What is the current share price of TCS?" (the reports do not contain it) and "What is Wipro's total revenue?" (no report loaded, refused before any search).
5. **Trap question:** "Who is the current CEO of TCS and what is the capital of India?" shows no outside knowledge leaks in.
6. **Comparison chart tab:** pick revenue, switch bar / horizontal bar / KPI cards, hover a bar to show the fiscal year and PDF page, point to the warning that values are not yet checked by a person, and read the definition notes.
7. **Revenue composition:** show geography and vertical as stacked bar and donut; explain the category mapping.
8. **Bubble chart:** revenue vs margin, sized by employees.
9. Open one cited PDF page next to the app to show the quote is really there.

Note for the demo: the index currently covers PDF pages 1-40, so questions about later pages (for example attrition) will say "Not available" until the Colab ingest is done. Use the demo questions above, which are on early pages.

## Likely questions and short answers
**How do you stop hallucinations?** Four layers: only retrieved passages are sent to the model; every claim needs an exact quote; the code verifies the quote is in the passage and that figures in the answer appear in a quote; and anything unsupported becomes "Not available in the reports."

**What if the model's quote is slightly wrong?** It is rejected. We compare after removing spaces and punctuation, so line breaks and kerning do not matter, but a different word or number fails. A unit test corrupts a quote on purpose to prove this.

**Why hybrid search?** Embeddings capture meaning but can blur exact numbers and names; BM25 catches exact terms. RRF merges both, and the reranker orders the best candidates.

**Why can a score not reject every unanswerable question?** "TCS share price" scores 0.54 because the report talks about TCS and shares. So the score is only one gate; the LLM's `found` flag and the quote check are the others.

**Why PDF page numbers and not printed ones?** They are unambiguous and match what a PDF viewer shows. Printed labels differ (Infosys prints two per spread).

**How were the chart values obtained, and are they correct?** A script read them from the PDF text with page and exact quote, then it was deleted. They are marked unverified until a person checks them; the chart warns about this. We found and documented definition differences (adjusted margin, EBIT excluding a charge, permanent-only headcount).

**Why is ingestion slow and what is the plan?** BGE-M3 on CPU takes about 1.5-3.5 seconds per chunk; the full set is about 6,500 chunks. We run it on a Colab GPU and copy back `data/processed/` and `qdrant_data/` (`docs/COLAB_INGEST.md`).

**Are fiscal years comparable?** Yes: all three are FY2025-26, year ended 31 March 2026, read from the PDFs. The chart would warn if they differed.

**What are the limitations?** Index covers pages 1-40 until the full ingest; values await human checking; CPU answers take 20-60 seconds; margin and headcount definitions differ by company; not hosted publicly.

**How is the API key protected?** It lives in `.env`, which is git-ignored; `.env.example` holds a placeholder. We searched the entire git history for the key before each push.

**What would you do next?** Run the full ingest, human-verify every chart value, add multi-year trends, host the app, and re-tune the relevance threshold on the full index.
