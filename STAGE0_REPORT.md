# Stage 0 Report: Environment and foundation

## check_pdfs.py (exit code 0)
```
TCS        OK    pages= 360 avg_chars/page=   3107 (sampled 30)  annual-report-2025-2026-TCS.pdf
Infosys    OK    pages= 383 avg_chars/page=   3295 (sampled 32)  infosys-ar-26.pdf
HCLTech    OK    pages= 462 avg_chars/page=   2759 (sampled 31)  Annual-Report-2025-26-HCL.pdf
```
No scans, none missing.

## Fiscal years (read from the PDFs, not assumed)
All three are FY2025-26, year ended 31 March 2026 (TCS p5 states "year ended March 31, 2026"; Infosys and HCLTech covers and text say "2025-26" / "FY26"). Fiscal years are identical, so no cross-period warning is needed for this set.

## DeepSeek test (scripts/test_llm.py)
`LLM_MODEL=deepseek-chat`, `LLM_BASE_URL=https://api.deepseek.com`
```
model: deepseek-flash
reply: ReportLens LLM OK
```
(The API reports the served model as `deepseek-flash` for the `deepseek-chat` alias.)

## Models (scripts/download_models.py)
- BAAI/bge-m3: loaded, dense dim 1024
- BAAI/bge-reranker-v2-m3: loaded, test score computed
- Cache: `~/.cache/huggingface/hub` (CPU only, torch 2.15.0+cpu)

## Install notes
- `transformers<4.50` (first guess) broke FlagEmbedding 1.4.2 (`unexpected keyword argument 'dtype'`). Removed the pin; works with transformers 5.24.1, huggingface_hub 2.5.0, datasets upgraded to match.

## Git checks
- `.env`, `data/pdfs/`, `.venv/` confirmed ignored by `git check-ignore`; the API key value appears in no tracked or untracked-unignored file.

## Open items
- Blueprint Section 7 was not available to Claude Code; folder layout, requirements.txt, config.py and check_pdfs.py were written from the stage spec and README. Diff against the blueprint.
- `report_title` values are descriptive (from covers/metadata); verify against the source register.
