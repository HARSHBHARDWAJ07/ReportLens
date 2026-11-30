"""Load BGE-M3 and bge-reranker-v2-m3 once so they are cached locally."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from FlagEmbedding import BGEM3FlagModel, FlagReranker

print("Loading", config.EMBED_MODEL, flush=True)
m = BGEM3FlagModel(config.EMBED_MODEL, use_fp16=False)
print("embed dim:", len(m.encode(["hello"])["dense_vecs"][0]), flush=True)

print("Loading", config.RERANK_MODEL, flush=True)
r = FlagReranker(config.RERANK_MODEL, use_fp16=False)
print("rerank score:", r.compute_score(("revenue", "Total revenue grew 5%")), flush=True)
print("DONE", flush=True)

