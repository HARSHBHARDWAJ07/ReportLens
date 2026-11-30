"""Ingest annual-report PDFs: page-accurate text/table chunks -> BGE-M3 -> Qdrant + chunks.jsonl.

Usage:
    python ingest.py --max-pages 40      # quick dev run
    python ingest.py                     # full run
    python ingest.py --only TCS          # NOTE: replaces the whole collection with just TCS

Only one process may open qdrant_data at a time.
"""
import argparse
import json
import re
import time

import numpy as np
import pdfplumber
import pymupdf

import config

NUMERIC_RATIO = 0.10   # share of digit characters above which a page is "number heavy"
MIN_TABLE_ROWS = 3


# ---------- Part 1: extraction and chunking ----------

def clean(text: str) -> str:
    """Join hyphenated line-break words, normalise whitespace."""
    text = text.replace("Â­", "")                       # soft hyphens
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)       # infor-\nmation -> information
    text = re.sub(r"[ \tÂ ]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def looks_fragmented(text: str) -> bool:
    """TCS-style extraction splits words into single letters ('Ab out th e')."""
    toks = text.split()
    if len(toks) < 30:
        return False
    singles = sum(1 for t in toks if len(t) == 1 and t.lower() not in "ai&-â€“â€¢|")
    return singles / len(toks) > 0.12


def split_text(text: str, size: int, overlap: int) -> list[str]:
    """Split one page's text into chunks <= size chars, on paragraph/sentence/space boundaries."""
    if len(text) <= size:
        return [text] if text else []
    out, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            window = text[start:end]
            cut = max(window.rfind("\n\n"), window.rfind(". "), window.rfind("\n"), window.rfind(" "))
            if cut > size * 0.5:
                end = start + cut + 1
        piece = text[start:end].strip()
        if piece:
            out.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return out


def number_heavy(text: str) -> bool:
    chars = [c for c in text if not c.isspace()]
    return len(chars) > 200 and sum(c.isdigit() for c in chars) / len(chars) > NUMERIC_RATIO


def table_chunks(rows: list[list], size: int) -> list[str]:
    """Render a table as pipe rows; split to <= size chars, repeating the header row on each piece."""
    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in rows]
    rows = [r for r in rows if any(r)]
    if len(rows) < MIN_TABLE_ROWS:
        return []
    lines = [" | ".join(r) for r in rows]
    header, body = lines[0][: size // 2], lines[1:]
    pieces, cur = [], [header]
    for ln in body:
        ln = ln[: size - len(header) - 2]
        if len("\n".join(cur + [ln])) > size and len(cur) > 1:
            pieces.append("\n".join(cur))
            cur = [header]
        cur.append(ln)
    if len(cur) > 1:
        pieces.append("\n".join(cur))
    return pieces


def extract_company(key: str, meta: dict, max_pages: int | None):
    """Yield chunk dicts for one company. `page` is 1-based; chunks never span pages."""
    path = config.PDF_DIR / meta["pdf"]
    doc = pymupdf.open(path)
    n = doc.page_count if not max_pages else min(max_pages, doc.page_count)
    base = {
        "company": key, "file": meta["pdf"], "fiscal_year": meta["fiscal_year"],
        "report_title": meta["report_title"], "url": meta["url"],
    }
    plumber = pdfplumber.open(path)
    try:
        for i in range(n):
            page_no = i + 1
            raw = doc[i].get_text()
            pl_page = plumber.pages[i]
            if looks_fragmented(raw):
                raw = pl_page.extract_text() or ""
            text = clean(raw)
            for piece in split_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP):
                yield {**base, "page": page_no, "chunk_type": "text", "text": piece}
            if number_heavy(text):
                try:
                    tables = pl_page.extract_tables()
                except Exception:
                    tables = []
                for t in tables:
                    for piece in table_chunks(t, config.CHUNK_SIZE):
                        yield {**base, "page": page_no, "chunk_type": "table", "text": piece}
            if page_no % 50 == 0:
                print(f"  [{key}] page {page_no}/{n}", flush=True)
            pl_page.flush_cache()
    finally:
        plumber.close()


# ---------- Part 2: embedding and storage ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=None)
    ap.add_argument("--only", choices=list(config.COMPANIES), default=None,
                    help="process one company (replaces the whole collection)")
    ap.add_argument("--from-vectors", action="store_true",
                    help="rebuild Qdrant from existing chunks.jsonl + vectors.npy (no extraction/embedding)")
    args = ap.parse_args()

    from qdrant_client import QdrantClient, models

    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if args.from_vectors:
        chunks = [json.loads(l) for l in open(config.CHUNKS_FILE, encoding="utf-8")]
        vectors = np.load(config.VECTORS_FILE)
        assert len(chunks) == len(vectors), "chunks.jsonl and vectors.npy are out of sync"
        store(chunks, vectors)
        return

    from FlagEmbedding import BGEM3FlagModel
    chunks, timings = [], {}
    companies = {k: v for k, v in config.COMPANIES.items() if args.only in (None, k)}

    for key, meta in companies.items():
        t0 = time.time()
        print(f"[{key}] extracting {meta['pdf']}", flush=True)
        before = len(chunks)
        chunks.extend(extract_company(key, meta, args.max_pages))
        timings[key] = {"extract_s": round(time.time() - t0, 1), "chunks": len(chunks) - before}
        print(f"[{key}] {timings[key]['chunks']} chunks in {timings[key]['extract_s']}s", flush=True)

    print(f"Loading {config.EMBED_MODEL}", flush=True)
    model = BGEM3FlagModel(config.EMBED_MODEL, use_fp16=False)

    vectors = np.zeros((len(chunks), config.EMBED_DIM), dtype=np.float32)
    for key in companies:
        idx = [i for i, c in enumerate(chunks) if c["company"] == key]
        t0 = time.time()
        for b in range(0, len(idx), config.EMBED_BATCH):
            batch = idx[b:b + config.EMBED_BATCH]
            out = model.encode([chunks[i]["text"] for i in batch],
                               batch_size=config.EMBED_BATCH, max_length=config.EMBED_MAX_LEN)
            vectors[batch] = out["dense_vecs"]
            done = b + len(batch)
            if (b // config.EMBED_BATCH) % 10 == 0 or done == len(idx):
                el = time.time() - t0
                eta = el / done * (len(idx) - done)
                print(f"[{key}] embedded {done}/{len(idx)}  {el:.0f}s elapsed, ~{eta:.0f}s left", flush=True)
        timings[key]["embed_s"] = round(time.time() - t0, 1)

    with open(config.CHUNKS_FILE, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    np.save(config.VECTORS_FILE, vectors)
    store(chunks, vectors)
    print("timings:", json.dumps(timings), flush=True)


def store(chunks, vectors):
    """Replace the Qdrant collection with these chunks (point id = line number in chunks.jsonl)."""
    from qdrant_client import QdrantClient, models
    client = QdrantClient(path=str(config.QDRANT_PATH))
    if client.collection_exists(config.COLLECTION):
        client.delete_collection(config.COLLECTION)
    client.create_collection(
        config.COLLECTION,
        vectors_config=models.VectorParams(size=config.EMBED_DIM, distance=models.Distance.COSINE),
    )
    for s in range(0, len(chunks), 256):
        client.upsert(config.COLLECTION, points=[
            models.PointStruct(id=i, vector=vectors[i].tolist(), payload=chunks[i])
            for i in range(s, min(s + 256, len(chunks)))
        ])
    n = client.count(config.COLLECTION).count
    client.close()
    print(f"DONE: {len(chunks)} chunks written, {n} points in '{config.COLLECTION}'", flush=True)


if __name__ == "__main__":
    main()


