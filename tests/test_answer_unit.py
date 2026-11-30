"""Unit checks for the citation guard. No models or network needed (retrieve and the LLM are stubbed)."""
import answer as A

HIT = {"company": "Infosys", "file": "infosys-ar-26.pdf", "fiscal_year": "FY2025-26", "report_title": "T",
       "url": "u", "page": 10, "chunk_type": "text", "score": 0.9,
       "text": "About Infosys\nCorporate overview\n3,28,594\nEmployees\n1,965\nActive clients"}


def _stub(monkeypatch, llm):
    monkeypatch.setattr(A.R, "retrieve", lambda q: {"status": "ok", "reason": "", "hits": [HIT]})
    monkeypatch.setattr(A, "call_llm", llm)


def good(q, ctx):
    return {"found": True, "answer": "Infosys had 3,28,594 employees.",
            "citations": [{"passage": 1, "quote": "3,28,594\nEmployees"}]}


def test_valid_quote_is_answered(monkeypatch):
    _stub(monkeypatch, good)
    r = A.answer("employees of Infosys")
    assert r["status"] == "answered" and r["citations"][0]["page"] == 10


def test_corrupted_quote_is_rejected(monkeypatch):
    _stub(monkeypatch, lambda q, c: {"found": True, "answer": "Infosys had 3,28,594 employees.",
                                    "citations": [{"passage": 1, "quote": "3,99,999 Employees"}]})
    r = A.answer("employees of Infosys")
    assert r["status"] == "not_found" and r["answer"] == A.NOT_FOUND and r["passages"]


def test_number_not_in_quote_is_rejected(monkeypatch):
    _stub(monkeypatch, lambda q, c: {"found": True, "answer": "Infosys had 4,00,000 employees.",
                                    "citations": [{"passage": 1, "quote": "3,28,594\nEmployees"}]})
    assert A.answer("employees of Infosys")["status"] == "not_found"


def test_llm_failure_is_status_error(monkeypatch):
    def boom(q, c):
        raise RuntimeError("401 bad key")
    _stub(monkeypatch, boom)
    r = A.answer("employees of Infosys")
    assert r["status"] == "error" and r["passages"]


def test_unknown_company_refused_without_llm(monkeypatch):
    monkeypatch.setattr(A.R, "retrieve", lambda q: {"status": "unknown_company", "reason": "no Wipro", "hits": []})
    monkeypatch.setattr(A, "call_llm", lambda q, c: (_ for _ in ()).throw(AssertionError("LLM called")))
    r = A.answer("Wipro revenue")
    assert r["status"] == "unknown_company" and r["answer"] == A.NOT_FOUND
