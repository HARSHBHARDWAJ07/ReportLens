import metrics as M

FULL = {"value": 25.0, "unit": "%", "fiscal_year": "FY2025-26", "page": 24, "quote": "q", "verified_by": "A"}


def test_null_values_warn_and_are_not_plotted():
    m = {"label": "x", "unit": "%", "values": {"TCS": {**FULL, "value": None}}}
    p = M.prepare(m)
    assert p["rows"] == [] and any("not filled in" in w for w in p["warnings"])


def test_year_and_unit_mismatch_warn():
    m = {"label": "x", "unit": "%", "values": {"TCS": FULL, "Infosys": {**FULL, "fiscal_year": "FY2024-25", "unit": "ratio"}}}
    w = " ".join(M.prepare(m)["warnings"])
    assert "Fiscal years differ" in w and "Units differ" in w


def test_missing_quote_or_verifier_blocks_row():
    m = {"label": "x", "unit": "%", "values": {"TCS": {**FULL, "quote": ""}, "Infosys": {**FULL, "verified_by": ""}}}
    assert M.prepare(m)["rows"] == []


def test_shipped_metrics_json_loads():
    assert "operating_margin" in M.load()
