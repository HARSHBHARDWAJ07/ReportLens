import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from streamlit.testing.v1 import AppTest
at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=120).run()
assert not at.exception, at.exception
for k in ("revenue", "operating_margin", "employees", "attrition"):
    for kind in ("Bar", "Horizontal bar", "KPI cards"):
        at.selectbox[0].set_value(k); at.radio[0].set_value(kind); at.run()
        assert not at.exception, (k, kind, at.exception)
print("rendered all 4 metrics x 3 chart types; last warnings:", [w.value[:70] for w in at.warning]); print("metric cards:", len(at.metric))
