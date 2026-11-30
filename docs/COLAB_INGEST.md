# Running ingestion on a Colab GPU

CPU embedding with BGE-M3 measured at roughly 1-1.5 s per chunk (12 threads, no GPU), so a full
ingest of ~6,500 chunks would take about 2 hours. On a free Colab T4 it takes a few minutes.

1. Colab: Runtime > Change runtime type > T4 GPU.
2. Upload the repo (or `git clone`) and the three PDFs into `data/pdfs/` with the names in `config.py`.
3. Run:
   ```
   !pip install -q pymupdf pdfplumber FlagEmbedding qdrant-client python-dotenv numpy
   !python ingest.py
   ```
   (For speed on GPU set `use_fp16=True` in `ingest.py`'s `BGEM3FlagModel(...)` call.)
4. Download these two folders and put them in the same place in your local clone:
   - `data/processed/`  (chunks.jsonl, vectors.npy)
   - `qdrant_data/`
5. Locally, make sure no other process (Streamlit, a second ingest) has `qdrant_data/` open.
   Qdrant local mode allows only one process at a time.

If only `data/processed/` is copied back, rebuild the Qdrant store with `python ingest.py --from-vectors`
(no re-embedding).
