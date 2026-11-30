"""Headless Streamlit smoke test (no browser): ask an answerable and an unknown-company question via the chat box."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from streamlit.testing.v1 import AppTest

at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=300).run()
assert not at.exception, at.exception
for q in ("How many employees does Infosys have?", "What is Wipro's total revenue?"):
    at.chat_input[0].set_value(q).run()
    assert not at.exception, at.exception
print("chat messages:", [(m.name, m.markdown[0].value[:70]) for m in at.chat_message])
