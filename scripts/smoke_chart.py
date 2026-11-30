"""Headless check of the chart tab: empty template -> warnings; synthetic TEST data (temp file) -> bars. Not real data."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import metrics
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
at = AppTest.from_file(APP, default_timeout=120).run()
assert not at.exception, at.exception
print("template warnings:", [w.value for w in at.warning])

fake = {"m": {"label": "TEST", "unit": "%", "values": {
    c: {"value": 1.0, "unit": "%", "fiscal_year": fy, "page": 1, "quote": "synthetic", "verified_by": "test"}
    for c, fy in (("TCS", "FY2025-26"), ("Infosys", "FY2024-25"), ("HCLTech", "FY2025-26"))}}}
tmp = Path(tempfile.mkdtemp()) / "m.json"; tmp.write_text(json.dumps(fake))
metrics.METRICS_FILE = tmp
at = AppTest.from_file(APP, default_timeout=120).run()
assert not at.exception, at.exception
print("fake data warnings:", [w.value for w in at.warning]); print("dataframes:", len(at.dataframe))
