"""Stage 1 gate checks on chunks.jsonl and the Qdrant collection."""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

rows = [json.loads(l) for l in open(config.CHUNKS_FILE, encoding="utf-8")]
print("lines:", len(rows))
print(sorted(collections.Counter((r["company"], r["chunk_type"]) for r in rows).items()))
print("page min/max:", min(r["page"] for r in rows), max(r["page"] for r in rows))
txt = [r for r in rows if r["chunk_type"] == "text"]
print("max text len:", max(len(r["text"]) for r in txt), " max table len:",
      max((len(r["text"]) for r in rows if r["chunk_type"] == "table"), default=0))
print("hyphen-split like 'infor-mation':", sum(bool(re.search(r"[a-z]-\n[a-z]", r["text"])) for r in rows))
for c in config.COMPANIES:
    t = [r for r in rows if r["company"] == c and r["chunk_type"] == "table"]
    print(f"{c}: tables={len(t)}")
    if t:
        s = t[len(t) // 2]
        print(f"--- sample table  p{s['page']}\n{s['text'][:450]}")
    s = [r for r in rows if r["company"] == c and r["chunk_type"] == "text"][20]
    print(f"--- sample text p{s['page']}\n{s['text'][:300]}")

from qdrant_client import QdrantClient
cl = QdrantClient(path=str(config.QDRANT_PATH))
info = cl.get_collection(config.COLLECTION)
print("qdrant points:", cl.count(config.COLLECTION).count, "dim:", info.config.params.vectors.size)
cl.close()
