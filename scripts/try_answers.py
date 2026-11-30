"""Run questions through answer() and print status/answer/citations (Stage 4 report)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from answer import answer

QS = sys.argv[1:] or [
    "How many employees does Infosys have?",
    "What was HCLTech's revenue in US dollars?",
    "What was TCS's operating margin?",
    "What is the current share price of TCS?",
    "What is Wipro's total revenue?",
    "Which year was Infosys founded and by whom?",
]
for q in QS:
    r = answer(q)
    print(f"\nQ: {q}\n  status={r['status']}  answer={r['answer']!r}")
    if r["reason"]:
        print("  reason:", r["reason"])
    for c in r["citations"]:
        print(f"  cite: {c['company']} | {c['file']} | {c['fiscal_year']} | PDF p{c['page']} | {c['quote']!r}")
    print(f"  passages shown: {len(r['passages'])}")
