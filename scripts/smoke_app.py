"""Headless Streamlit smoke test (no browser): ask an answerable and an unknown-company question."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from streamlit.testing.v1 import AppTest

at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=300).run()
assert not at.exception, at.exception
for q in ("How many employees does Infosys have?", "What is Wipro's total revenue?"):
    at.text_input(key="q").set_value(q)
    next(b for b in at.button if b.label == "Ask").click()
    at.run()
    assert not at.exception, at.exception
    print("Q:", q)
    print("  success:", [s.value for s in at.success], "| warning:", [w.value for w in at.warning],
          "| expanders:", [e.label for e in at.expander])
