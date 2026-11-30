"""Grounded answers with verified citations.

answer(question) -> {"status": "answered" | "not_found" | "unknown_company" | "error",
                     "answer": str, "reason": str, "citations": [...], "passages": [...]}
A citation is kept only if its quote appears verbatim (after normalisation) in the retrieved
passage it points to. If none survive, the answer becomes not_found.
"""
import json
import re
import sys

import config
import retrieve as R

NOT_FOUND = "Not available in the reports."

SYSTEM = """You answer questions about company annual reports using ONLY the numbered passages provided.
Rules:
- Use no outside knowledge. If the passages do not contain the answer, set "found" to false.
- Every claim must be supported by a short quote copied EXACTLY (character for character) from a passage.
- If several companies are asked about, give one line per company, each with its own citation.
- Keep the answer short and state units and the fiscal year as written in the passage.
Respond with a single JSON object and nothing else (JSON only), in this shape:
{"found": true|false, "answer": "<text>", "citations": [{"passage": <number>, "quote": "<exact quote, at most 200 characters>"}]}"""


def build_context(hits: list[dict]) -> str:
    parts = []
    for n, h in enumerate(hits, 1):
        parts.append(f"[{n}] {h['company']} | {h['report_title']} | {h['fiscal_year']} | PDF page {h['page']}\n{h['text']}")
    return "\n\n".join(parts)


def call_llm(question: str, context: str) -> dict:
    """One JSON completion at temperature 0; retry once if the reply is not valid JSON."""
    from openai import OpenAI
    client = OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_BASE_URL, timeout=60)
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Question: {question}\n\nPassages:\n{context}\n\nReturn the JSON object."}]
    last = None
    for _ in range(2):
        r = client.chat.completions.create(model=config.LLM_MODEL, messages=msgs, temperature=0,
                                           response_format={"type": "json_object"}, max_tokens=700)
        last = r.choices[0].message.content or ""
        try:
            return json.loads(last)
        except json.JSONDecodeError:
            msgs = msgs + [{"role": "assistant", "content": last},
                           {"role": "user", "content": "That was not valid JSON. Return only the JSON object."}]
    raise ValueError(f"LLM did not return valid JSON: {last[:100]!r}")


def norm(s: str) -> str:
    """Lowercase and drop everything except letters and digits, so line breaks/spacing/quotes don't matter."""
    return re.sub(r"[^0-9a-z]+", "", (s or "").lower())


def quote_ok(quote: str, passage_text: str, min_len: int = 8) -> bool:
    q = norm(quote)
    return len(q) >= min_len and q in norm(passage_text)


def _numbers_supported(answer_text: str, quotes: list[str]) -> bool:
    """Every figure in the answer (decimals, comma-grouped, or 4+ digits, excluding years) must be in a quote."""
    qdigits = " ".join(re.sub(r"[^0-9.]", "", q) for q in quotes)
    qstream = re.sub(r"[^0-9]", "", " ".join(quotes))
    for m in re.findall(r"\d[\d,]*\.?\d*", answer_text):
        d = re.sub(r"[^0-9]", "", m)
        if len(d) < 3 or re.fullmatch(r"(19|20)\d\d", d):
            continue
        if d not in qstream and m.replace(",", "") not in qdigits:
            return False
    return True


def refuse(status: str, reason: str, r: dict | None = None) -> dict:
    return {"status": status, "answer": NOT_FOUND if status != "error" else "", "reason": reason,
            "citations": [], "passages": (r or {}).get("hits", []), "retrieval": {k: v for k, v in (r or {}).items() if k != "hits"}}


def answer(question: str) -> dict:
    r = R.retrieve(question)
    if r["status"] == "unknown_company":
        return refuse("unknown_company", r["reason"], r)
    if r["status"] != "ok":
        return refuse("not_found", r["reason"], r)

    hits = r["hits"]
    try:
        out = call_llm(question, build_context(hits))
    except Exception as e:  # fail soft: keep the passages visible
        return refuse("error", f"The language model call failed ({type(e).__name__}). Passages are shown below.", r)

    if not isinstance(out, dict) or not out.get("found"):
        return refuse("not_found", "The retrieved passages do not contain an answer.", r)

    citations = []
    for c in out.get("citations") or []:
        try:
            h = hits[int(c.get("passage")) - 1]
        except (TypeError, ValueError, IndexError, AttributeError):
            continue
        if quote_ok(str(c.get("quote", "")), h["text"]):
            citations.append({"company": h["company"], "file": h["file"], "fiscal_year": h["fiscal_year"],
                              "page": h["page"], "quote": str(c["quote"]).strip(), "url": h["url"],
                              "report_title": h["report_title"]})
    if not citations:
        return refuse("not_found", "The model's quote could not be verified in the retrieved passages.", r)
    text = str(out.get("answer", "")).strip()
    if not text or not _numbers_supported(text, [c["quote"] for c in citations]):
        return refuse("not_found", "The answer contained figures not present in the verified quotes.", r)
    return {"status": "answered", "answer": text, "reason": "", "citations": citations, "passages": hits,
            "retrieval": {k: v for k, v in r.items() if k != "hits"}}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = answer(" ".join(sys.argv[1:]) or "What was the attrition rate of Infosys?")
    print(f"status: {res['status']}\nanswer: {res['answer']}")
    if res["reason"]:
        print("reason:", res["reason"])
    for c in res["citations"]:
        print(f"  - {c['company']} | {c['file']} | {c['fiscal_year']} | PDF page {c['page']} | \"{c['quote']}\"")
    print(f"passages retrieved: {len(res['passages'])}")
