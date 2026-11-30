"""Central configuration for ReportLens."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

# --- Paths ---
PDF_DIR = ROOT / "data" / "pdfs"
PROCESSED_DIR = ROOT / "data" / "processed"
QDRANT_PATH = ROOT / "qdrant_data"
COLLECTION = "annual_reports"

# --- Models ---
EMBED_MODEL = "BAAI/bge-m3"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

# --- Ingestion ---
EMBED_DIM = 1024
CHUNK_SIZE = 1000      # max characters per text/table chunk
CHUNK_OVERLAP = 150
EMBED_BATCH = 16
EMBED_MAX_LEN = 512
CHUNKS_FILE = PROCESSED_DIR / "chunks.jsonl"
VECTORS_FILE = PROCESSED_DIR / "vectors.npy"

# --- Retrieval ---
DENSE_K = 30           # dense candidates per pass
BM25_K = 30            # BM25 candidates per pass
RRF_K = 60
RERANK_IN = 10         # fused candidates sent to the reranker, per pass (CPU reranking is slow)
PER_COMPANY_K = 3      # hits kept per company
USE_RERANKER = os.getenv("USE_RERANKER", "1") != "0"
RERANK_MIN = 0.15      # best reranker score below this -> not_found (tune in Stage 6)

# --- Source register: one entry per company ---
COMPANIES = {
    "TCS": {
        "name": "Tata Consultancy Services",
        "pdf": "annual-report-2025-2026-TCS.pdf",
        "fiscal_year": "FY2025-26",
        "report_title": "TCS Integrated Annual Report 2025-26",
        "url": "https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/ar/annual-report-2025-2026.pdf",
    },
    "Infosys": {
        "name": "Infosys Limited",
        "pdf": "infosys-ar-26.pdf",
        "fiscal_year": "FY2025-26",
        "report_title": "Infosys Integrated Annual Report 2025-26",
        "url": "https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf",
    },
    "HCLTech": {
        "name": "HCL Technologies",
        "pdf": "Annual-Report-2025-26-HCL.pdf",
        "fiscal_year": "FY2025-26",
        "report_title": "HCLTech Integrated Annual Report 2025-26",
        "url": "https://www.hcltech.com/hcl-annual-report-2026/pdfs/Annual-Report-2025-26.pdf",
    },
}

