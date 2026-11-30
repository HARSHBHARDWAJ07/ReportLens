"""Stage 2 gate checks. Run: python scripts/check_stage2.py"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from retrieve import retrieve

def show(q):
    t = time.time(); r = retrieve(q)
    print(f"{r['status']:16s} {time.time()-t:5.1f}s | {q}")
    for h in r["hits"][:3]:
        print(f"      {h['company']:8s} p{h['page']:<3d} {h['score']:.3f} {h['text'][:80]!r}")
    return r

r = show("How many employees does Infosys have?")
assert {h["company"] for h in r["hits"]} == {"Infosys"}
r = show("revenue of HCLTech")
assert {h["company"] for h in r["hits"]} == {"HCLTech"}
r = show("total revenue")
print("   no-company -> companies:", sorted({h["company"] for h in r["hits"]}), "hits:", len(r["hits"]))
assert len(r["hits"]) == 3 * config.PER_COMPANY_K
r = show("what is on page 16 of Infosys report")
assert r["status"] == "ok" and all(h["page"] == 16 for h in r["hits"])
show("What is Wipro's revenue and how does it compare to TCS?")
print("empty:", retrieve("")["status"], "| long:", retrieve("revenue " * 3000)["status"])
config.USE_RERANKER = False
r = show("employees of TCS"); print("USE_RERANKER=0 ok:", r["status"])
