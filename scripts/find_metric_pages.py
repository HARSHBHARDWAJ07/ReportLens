"""List candidate PDF pages per company for a metric, so a human can open and verify them.

Usage: python scripts/find_metric_pages.py "operating margin"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from retrieve import retrieve


def main():
    if len(sys.argv) < 2:
        sys.exit('usage: python scripts/find_metric_pages.py "operating margin"')
    metric = " ".join(sys.argv[1:])
    for key in config.COMPANIES:
        r = retrieve(f"{metric} {key}")
        print(f"\n== {key} ({config.COMPANIES[key]['pdf']}) status={r['status']}")
        for h in r["hits"]:
            snippet = h["text"][:110].replace("\n", " ")
            print(f"  PDF page {h['page']:4d}  {h['chunk_type']:5s}  score={h['score']:.3f}  {snippet}")


if __name__ == "__main__":
    main()
