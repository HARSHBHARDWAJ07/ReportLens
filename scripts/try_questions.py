"""Run a set of questions through retrieve() and print a status/score table (Stage 2 report)."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from retrieve import retrieve

QUESTIONS = [
    "What is Wipro revenue?",
    "attrition rate of Infosys",
    "What is the total revenue of TCS?",
    "How many employees does HCLTech have?",
    "What is the operating margin?",
    "Tell me about AI strategy at Infosys",
    "what is on page 16 of Infosys report",
    "What is the board of directors of TCS?",
    "What is the current share price of TCS?",
    "Did the Infosys CEO give a TV interview last week?",
    "What is the recipe for butter chicken?",
]

for q in QUESTIONS:
    t = time.time()
    r = retrieve(q)
    top = r["hits"][0] if r["hits"] else None
    cos = sorted({h["company"] for h in r["hits"]})
    print(f"{r['status']:16s} | {q}\n    top={(top['company'], top['page'], round(top['score'], 3)) if top else None} "
          f"companies={cos} {time.time()-t:.1f}s")
    for h in r["hits"][:3]:
        print(f"      {h['company']:8s} p{h['page']:<4d} {h['score']:.3f} {h['text'][:90]!r}")
