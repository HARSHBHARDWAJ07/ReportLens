# Stage 1 Report: Ingestion

## Dev ingest (`python ingest.py --max-pages 40`), no errors
| Company | text | table | total | extract s | embed s |
|---|---|---|---|---|---|
| TCS | 219 | 2 | 221 | 10.7 | 790 |
| Infosys | 203 | 0 | 203 | 2.4 | 456 |
| HCLTech | 117 | 0 | 117 | 1.6 | 240 |

541 lines in chunks.jsonl = 541 Qdrant points in `annual_reports`, dim 1024. Pages 1..40 (1-based).
Max text chunk 999 chars; max table chunk 982. Zero `infor-\nmation` style splits.
Spot check (random chunk per company vs the PDF page it cites): text found on that page for all three.

## Changes after the dev embed (code only; dev index not rebuilt)
- Table trigger lowered from digit ratio 0.18 to 0.10 (Infosys p16 five-year table was at 0.15). A re-extract of the same 40 pages now gives TCS 6, Infosys 2, HCLTech 0 tables.
- `(cid:NNNN)` unmapped-glyph tokens are stripped in `clean()`.
- The full ingest will use this code; the current dev index predates it.

## Extraction notes
- TCS text from PyMuPDF is fragmented ("Ab out th e Report"); pages with many single-letter tokens fall back to pdfplumber text.
- Joining hyphenated line breaks also merges genuine compounds ("retrievalaugmented"); accepted trade-off.
- Kerning gaps remain in some names ("V enkataraman").
- Infosys p16 table comes out one column per cell (values separated from labels). Hand-check chart values.

## Speed: CPU is too slow for the full run
BGE-M3 on this CPU: about 1.5-3.5 s per chunk. Full report set is about 1,205 pages, so roughly 6,500 chunks, which is several hours.
Full ingest was NOT started on CPU. Route: Colab GPU, see `docs/COLAB_INGEST.md` (copy back `data/processed/` and `qdrant_data/`, or run `python ingest.py --from-vectors`).

## Gate status
- [x] Dev ingest, all 3 companies have chunks
- [x] Clean text, text chunks <= 1000 chars
- [x] Min page 1; spot checks pass
- [~] Table chunks: exist (TCS, Infosys) after the threshold fix; HCLTech first 40 pages have none (narrative pages). Header row repeats on split pieces by construction; not yet seen on a split sample.
- [x] Qdrant `annual_reports`, 541 points = 541 lines, dim 1024
- [ ] Full ingest: pending Colab run (human). Streamlit not running, so nothing holds qdrant_data.
