# 2. Tech stack

| Layer | Technology | Why it was chosen | Where it is used |
|---|---|---|---|
| Language | Python 3.12 | Best ecosystem for PDF, embedding and LLM work | everywhere |
| PDF text | **PyMuPDF** (`pymupdf`) | Fast page-by-page text with reliable page indexes | `ingest.py` |
| PDF text fallback and tables | **pdfplumber** | Reads TCS pages correctly where PyMuPDF splits words into single letters; extracts tables | `ingest.py` |
| Embeddings | **BGE-M3** (`BAAI/bge-m3`, via FlagEmbedding) | Strong multilingual dense embeddings, 1024 dimensions | `ingest.py`, `retrieve.py` |
| Vector database | **Qdrant** (local mode, `qdrant_client`) | Runs from a folder with no server; supports filters on company and page | `ingest.py`, `retrieve.py` |
| Keyword search | **rank-bm25** (BM25Okapi) | Catches exact terms and numbers that embeddings can miss | `retrieve.py` |
| Rank fusion | **RRF** (Reciprocal Rank Fusion, written in code) | Merges dense and BM25 rankings without tuning score scales | `retrieve.py` |
| Reranker | **bge-reranker-v2-m3** (FlagEmbedding) | Re-scores the top candidates for relevance, gives a 0-1 score used as a gate | `retrieve.py` |
| LLM | **DeepSeek API** (`deepseek-chat`, through the `openai` client) | Cheap, supports JSON output; used at temperature 0 | `answer.py` |
| Web app | **Streamlit** | A usable interface with little code; chat widgets and tabs | `app.py` |
| Charts | **Plotly** (`plotly.express`) | Interactive hover to show the PDF page | `app.py` |
| Data handling | **pandas**, **NumPy** | Tables for charts; vector storage as `vectors.npy` | `app.py`, `ingest.py` |
| Config and secrets | **python-dotenv** | Keeps the API key in an ignored `.env` file | `config.py` |
| Tests | **pytest**, Streamlit `AppTest` | End-to-end tests, unit tests with stubbed LLM, headless UI checks | `tests/`, `scripts/smoke_*.py` |
| Models runtime | **PyTorch** (CPU build) | Required by FlagEmbedding; no GPU on the dev machine | installed separately |
| Source control | **Git and GitHub** | History and sharing | whole repo |
| Development assistant | **Claude Code** | Wrote and tested the code with the team | whole repo |

## Key concepts in plain language
- **Chunk:** a piece of a page (at most about 1000 characters) stored with its company, file, fiscal year, report title, URL and page number. Chunks never cross a page, so a citation can always name one page.
- **Dense search:** finds chunks whose meaning is close to the question.
- **BM25:** finds chunks that share the question's words and numbers.
- **RRF:** combines the two ranked lists; a chunk ranked high in both rises to the top.
- **Reranker:** a second model reads the question and each candidate together and scores how well they match. The score drives the "not found" gate.
- **Quote check:** the safety net. Even if retrieval and the LLM misjudge, an answer whose quote is not in the passage is discarded.
- **Page index vs printed page:** all pages are PDF indexes (1 = first page of the file). The printed page labels in the reports differ (Infosys prints two labels per spread), and the app never uses them.

## Design choices worth knowing
- Local Qdrant allows only one process to open `qdrant_data/` at a time; stop Streamlit before ingesting or running the end-to-end tests.
- Reranking on CPU is slow (15-35 s per company), so only 10 candidates per search pass are reranked (`RERANK_IN`).
- `RERANK_MIN = 0.15` is the relevance threshold. The reranker alone cannot refuse some in-domain unanswerable questions (for example "TCS share price" scored 0.54), which is why the quote check exists.
