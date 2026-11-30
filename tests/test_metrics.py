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


def test_script_extracted_rows_warn_until_human_checks():
    m = {"label": "x", "unit": "%", "values": {"TCS": {**FULL, "human_verified": False},
                                                "Infosys": {**FULL, "human_verified": True}}}
    w = " ".join(M.prepare(m)["warnings"])
    assert "Not yet checked by a person: TCS" in w and "Infosys" not in w.split("person:")[1].split(".")[0]


def test_shipped_metrics_are_complete():
    data = {k: v for k, v in M.load().items() if not k.startswith("_")}
    assert {"revenue", "operating_margin", "employees", "attrition"} <= set(data)
    for k, metric in data.items():
        p = M.prepare(metric)
        assert len(p["rows"]) == 3, (k, p["warnings"])
        assert all(r["page"] >= 1 and r["quote"] for r in p["rows"])


def test_breakdowns_present_and_sum_to_100():
    bds = M.load_breakdowns()
    assert {"geography", "vertical"} <= set(bds)
    for name, sec in bds.items():
        assert set(sec["companies"]) == {"TCS", "Infosys", "HCLTech"}
        rows = M.breakdown_frame(sec)
        for co in sec["companies"]:
            total = sum(r["value"] for r in rows if r["company"] == co)
            assert 99.0 <= total <= 101.0, (name, co, total)
        for c in sec["companies"].values():
            assert all(r["page"] >= 1 and r["quote"] for r in c["rows"])


def test_uk_and_continental_europe_are_merged():
    rows = M.breakdown_frame(M.load_breakdowns()["geography"])
    tcs_eu = [r for r in rows if r["company"] == "TCS" and r["category"] == "Europe"]
    assert len(tcs_eu) == 1 and abs(tcs_eu[0]["value"] - 32.8) < 0.2
