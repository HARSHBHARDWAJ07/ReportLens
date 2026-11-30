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
for b in ("geography", "vertical"):
    for kind in ("Stacked bar", "Donut"):
        at.radio(key="bkind").set_value(kind)
        at.run(); assert not at.exception, (b, kind, at.exception)
        at.radio[1].set_value(b); at.run(); assert not at.exception, (b, kind, at.exception)
print("rendered metric charts and both breakdowns (stacked bar + donut) without errors")
