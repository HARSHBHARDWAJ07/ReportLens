# ReportLens: Project Report

## Approach
ReportLens compares the FY2025-26 annual reports of TCS, Infosys and HCLTech. PDFs become page-accurate text and table chunks (page = 1-based PDF index), embedded with BGE-M3 into local Qdrant. Retrieval combines company and page filters, dense search, BM25, RRF fusion and a BGE reranker. A DeepSeek chatbot answers only from retrieved passages; a Streamlit app shows comparison charts.

## Tools
Python, PyMuPDF, pdfplumber, FlagEmbedding, Qdrant, rank-bm25, DeepSeek API, Streamlit, Plotly, pandas, pytest.

## Constraints
No GPU: CPU embedding takes hours, so the full ingest is planned on Colab. The current index covers only PDF pages 1-40 per company, so later pages are not yet searchable. CPU answers take 20-60 seconds.

## Assumptions
All three reports cover FY2025-26, read from the PDFs. Answers come from these PDFs only; other companies are refused.

## Design decisions
Chunks never cross pages, so every citation names a page. Each claim needs an exact quote verified against the retrieved passage, and figures in answers must appear in a verified quote. Unknown companies are refused before any search; missing information returns "Not available in the reports." An LLM failure shows an error, never an invented answer. Charts show units, fiscal years, PDF pages and definition caveats.

## AI support
Claude Code (Anthropic) wrote code and drafts. Chart values were extracted from the PDF text by script with page and quote, and stay marked unverified until a person checks every number and citation against the PDF.

## Prior work
Public libraries and models only; no earlier version is claimed.

## Status
Built: ingestion, hybrid retrieval, the chatbot, and charts for revenue, operating margin, employees, attrition, and revenue by geography and vertical. 22 end-to-end tests pass (one skipped, needing the full index) plus unit tests. Planned: full ingest, human verification, hosted deployment.

## Failed attempts
1. CPU ingestion was too slow (about 1.5-3.5 s per chunk); moved to Colab.
2. TCS text was fragmented; pdfplumber is the fallback.
3. The relevance score alone could not refuse in-domain unanswerable questions; the quote check does.
