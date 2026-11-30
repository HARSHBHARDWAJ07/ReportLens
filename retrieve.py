"""Hybrid retrieval: company/page filters -> dense (Qdrant) + BM25 -> RRF -> BGE reranker -> relevance gate.

retrieve(question) -> {"status": "ok" | "not_found" | "unknown_company",
                       "reason": str, "companies": [...], "page": int | None, "year": str | None,
                       "hits": [{company, file, fiscal_year, page, chunk_type, text, score, ...}]}
`page` in every hit is the 1-based PDF page index (not the printed page label).
"""
import json
import re

import config

# ---------- query understanding ----------

ALIASES = {
    "TCS": ["tcs", "tata consultancy services", "tata consultancy"],
    "Infosys": ["infosys", "infy"],
    "HCLTech": ["hcltech", "hcl technologies", "hcl tech", "hcl"],
}
# Companies we do not hold reports for: ask about them -> unknown_company, no search.
OTHER_COMPANIES = [
    "wipro", "cognizant", "accenture", "tech mahindra", "techm", "ltimindtree", "lti mindtree",
    "mindtree", "capgemini", "ibm", "mphasis", "coforge", "persistent systems", "hexaware",
    "genpact", "birlasoft", "zensar", "cyient", "oracle", "microsoft", "google", "amazon",
    "deloitte", "infosys bpm_",
]


def _has(term: str, q: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", q) is not None


def detect_company(question: str) -> tuple[list[str], list[str]]:
    """Return (known company keys named, unknown company names named)."""
    q = question.lower()
    known = [k for k, names in ALIASES.items() if any(_has(n, q) for n in names)]
    unknown = [o for o in OTHER_COMPANIES if _has(o, q)]
    return known, unknown


def detect_page(question: str) -> int | None:
    m = re.search(r"\b(?:page|pg|p\.)\s*(?:no\.?\s*)?(\d{1,4})\b", question, re.I)
    return int(m.group(1)) if m else None


def detect_year(question: str) -> str | None:
    m = re.search(r"\bFY\s?-?(\d{4}|\d{2})\b|\b(20\d{2})\s*[-/]\s*(\d{2,4})\b", question, re.I)
    if not m:
        return None
    if m.group(1):
        y = m.group(1)
        return "FY20" + y if len(y) == 2 else "FY" + y
    return f"FY{m.group(2)}-{m.group(3)[-2:]}"


# ---------- stores (lazy, process-wide singletons) ----------

_S: dict = {}


def _chunks():
    if "chunks" not in _S:
        _S["chunks"] = [json.loads(l) for l in open(config.CHUNKS_FILE, encoding="utf-8")]
    return _S["chunks"]


def _tok(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def _bm25():
    """One BM25 index per company: {company: (BM25Okapi, [chunk ids])}."""
    if "bm25" not in _S:
        from rank_bm25 import BM25Okapi
        by: dict = {}
        for i, c in enumerate(_chunks()):
            by.setdefault(c["company"], []).append(i)
        _S["bm25"] = {co: (BM25Okapi([_tok(_chunks()[i]["text"]) for i in ids]), ids) for co, ids in by.items()}
    return _S["bm25"]


def _qdrant():
    if "qdrant" not in _S:
        from qdrant_client import QdrantClient
        _S["qdrant"] = QdrantClient(path=str(config.QDRANT_PATH))
    return _S["qdrant"]


def _embedder():
    if "embedder" not in _S:
        from FlagEmbedding import BGEM3FlagModel
        _S["embedder"] = BGEM3FlagModel(config.EMBED_MODEL, use_fp16=False)
    return _S["embedder"]


def _reranker():
    if "reranker" not in _S:
        from FlagEmbedding import FlagReranker
        _S["reranker"] = FlagReranker(config.RERANK_MODEL, use_fp16=False)
    return _S["reranker"]


# ---------- search pieces ----------

def qfilter(company: str | None, page: int | None):
    from qdrant_client import models
    must = []
    if company:
        must.append(models.FieldCondition(key="company", match=models.MatchValue(value=company)))
    if page:
        must.append(models.FieldCondition(key="page", match=models.MatchValue(value=page)))
    return models.Filter(must=must) if must else None


def passes(companies: list[str], page: int | None) -> list[tuple[str | None, int | None]]:
    """One search pass per company: the named ones, or all of them when none is named."""
    return [(c, page) for c in (companies or list(config.COMPANIES))]


def dense_search(qvec, company, page, k=None) -> list[int]:
    res = _qdrant().query_points(config.COLLECTION, query=qvec, query_filter=qfilter(company, page),
                                 limit=k or config.DENSE_K, with_payload=False)
    return [p.id for p in res.points]


def bm25_search(question, company, page, k=None) -> list[int]:
    idx = _bm25().get(company)
    if idx is None:
        return []
    bm, ids = idx
    scores = bm.get_scores(_tok(question))
    order = sorted(range(len(ids)), key=lambda j: -scores[j])
    out = []
    for j in order:
        if scores[j] <= 0:
            break
        if page and _chunks()[ids[j]]["page"] != page:
            continue
        out.append(ids[j])
        if len(out) >= (k or config.BM25_K):
            break
    return out


def rrf(*rankings: list[int], k: int | None = None) -> list[tuple[int, float]]:
    k = k or config.RRF_K
    score: dict[int, float] = {}
    for r in rankings:
        for rank, cid in enumerate(r):
            score[cid] = score.get(cid, 0.0) + 1.0 / (k + rank + 1)
    return sorted(score.items(), key=lambda x: -x[1])


def rerank(question: str, fused: list[tuple[int, float]]) -> list[tuple[int, float]]:
    """Return [(chunk id, score)] best first. Reranker scores are sigmoid-normalised (0..1)."""
    cand = fused[: config.RERANK_IN]
    if not cand:
        return []
    if not config.USE_RERANKER:
        return cand
    pairs = [(question, _chunks()[i]["text"]) for i, _ in cand]
    scores = _reranker().compute_score(pairs, normalize=True)
    if not isinstance(scores, list):
        scores = [scores]
    return sorted(((i, float(s)) for (i, _), s in zip(cand, scores)), key=lambda x: -x[1])


# ---------- main entry ----------

def _hit(cid: int, score: float) -> dict:
    return {**_chunks()[cid], "id": cid, "score": score}


def retrieve(question: str) -> dict:
    question = (question or "").strip()
    out = {"status": "ok", "reason": "", "companies": [], "unknown": [], "page": None, "year": None, "hits": []}
    if not question:
        return {**out, "status": "not_found", "reason": "Empty question."}

    known, unknown = detect_company(question)
    if unknown and not known:
        return {**out, "status": "unknown_company",
                "reason": f"No report loaded for: {', '.join(u.title() for u in unknown)}. "
                          f"Available: {', '.join(config.COMPANIES)}."}
    page, year = detect_page(question), detect_year(question)
    out.update(companies=known, unknown=[u.title() for u in unknown], page=page, year=year)

    qvec = _embedder().encode([question], max_length=config.EMBED_MAX_LEN)["dense_vecs"][0].tolist()
    hits = []
    for company, pg in passes(known, page):
        fused = rrf(dense_search(qvec, company, pg), bm25_search(question, company, pg))
        ranked = rerank(question, fused)[: config.PER_COMPANY_K]
        hits += [_hit(i, s) for i, s in ranked]
    hits.sort(key=lambda h: -h["score"])
    out["hits"] = hits

    if not hits:
        return {**out, "status": "not_found",
                "reason": "No passages matched" + (f" on page {page}." if page else ".")}
    if config.USE_RERANKER and not page and hits[0]["score"] < config.RERANK_MIN:
        return {**out, "status": "not_found",
                "reason": f"Best relevance {hits[0]['score']:.2f} is below the threshold {config.RERANK_MIN}."}
    return out

