"""Check that each configured PDF exists and has a machine-readable text layer.

Exit code 0 only if every PDF is present and none looks like a scan.
"""
import sys
from pathlib import Path

import fitz  # PyMuPDF

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config

SAMPLE_PAGES = 30
MIN_AVG_CHARS = 300


def main() -> int:
    bad = False
    for key, c in config.COMPANIES.items():
        path = config.PDF_DIR / c["pdf"]
        if not path.exists():
            print(f"{key:10s} MISSING  {path}")
            bad = True
            continue
        doc = fitz.open(path)
        n = doc.page_count
        step = max(1, n // SAMPLE_PAGES)
        pages = list(range(0, n, step))
        avg = sum(len(doc[i].get_text()) for i in pages) / len(pages)
        status = "OK" if avg >= MIN_AVG_CHARS else "SCAN"
        if status == "SCAN":
            bad = True
        print(f"{key:10s} {status:5s} pages={n:4d} avg_chars/page={avg:7.0f} (sampled {len(pages)})  {c['pdf']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
