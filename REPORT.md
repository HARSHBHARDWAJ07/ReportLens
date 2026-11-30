# ReportLens: Checkpoint Report

## Approach
ReportLens compares FY2025-26 annual reports of TCS, Infosys and HCLTech. PDFs are split into page-accurate text and table chunks (page = 1-based PDF index), embedded with BGE-M3 and stored in local Qdrant. Retrieval combines company and page filters, dense search, BM25, RRF fusion and a BGE reranker with a relevance threshold. Built and tested: ingestion and retrieval. Planned: grounded answers with quote-checked citations, a Streamlit Q&A tab, and one human-verified comparison chart.

## Tools
Python, PyMuPDF, pdfplumber, FlagEmbedding (BGE-M3, bge-reranker-v2-m3), Qdrant, rank-bm25, DeepSeek API (connection tested), Streamlit and Plotly (planned).

## Constraints
No GPU: CPU embedding takes hours, so the full ingest is planned on Colab. So far only a 40-page-per-company development index exists. CPU reranking is slow, about 15-35 seconds per company.

## Assumptions
The three reports are the 2025-26 editions (year ended 31 March 2026), read from the PDFs. All answers must come from these PDFs only. Questions about other companies are refused.

## Design decisions
Chunks never cross pages, so every citation can name a page. Unknown companies return before any search. Pages named in a question bypass the relevance gate. Fiscal years are read from the documents, not assumed.

## AI support
Claude Code (Anthropic) assisted with code and drafting. Every number and citation will be checked by a person against the PDF before it is presented as verified; nothing here has been human-verified yet beyond spot checks.

## Prior work
Public libraries and models only. No earlier version of this system is claimed.

## Failed attempts
1. Full CPU ingestion was too slow (about 1.5-3.5 seconds per chunk), so it moved to Colab.
2. PyMuPDF text on TCS pages was fragmented into single letters; pdfplumber is used as a fallback.
3. The table trigger missed a five-year financial table at the first threshold; it was lowered and the missed table now extracts.
